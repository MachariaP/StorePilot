import stripe
from django.conf import settings
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, serializers, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.authentication import JWTAuthentication

from .cart import price_line
from .models import Cart, CartOrder, Category, FlashSale, Product
from .orders import apply_coupon, place_order
from .payments import check_mpesa, start_mpesa, start_payment, verify_payment
from .serializers import (
    ApplyCouponSerializer,
    CartInputSerializer,
    CartOrderSerializer,
    CartSerializer,
    CategoryListSerializer,
    MpesaSerializer,
    OrderInputSerializer,
    ProductFilterSerializer,
    ProductSerializer,
    ReviewInputSerializer,
    ReviewSerializer,
    VerifyPaymentSerializer,
)


def public_products():
    """Only products on sale, with everything the serializer reads."""
    return (Product.on_sale()
            .select_related('category', 'vendor')
            .prefetch_related('gallery', 'specifications', 'sizes', 'colors', 'reviews'))


class CategoryListAPIView(generics.ListAPIView):
    on_sale = Q(product__status=Product.Status.PUBLISHED, product__vendor__active=True)
    queryset = Category.objects.filter(active=True).annotate(product_count=Count('product', filter=on_sale)).order_by('title')
    serializer_class = CategoryListSerializer
    permission_classes = [AllowAny]

    def list(self, request):
        """Top categories, each with the ones inside it. Counts include everything below."""
        inside = {}
        for category in self.get_queryset():
            inside.setdefault(category.parent_id, []).append(category)

        def node(category):
            children = [node(child) for child in inside.get(category.pk, [])]
            data = self.get_serializer(category).data
            data['product_count'] += sum(child['product_count'] for child in children)
            return {**data, 'children': children}

        # Reached from the top, so whatever is inside a hidden category stays hidden
        return Response([node(category) for category in inside.get(None, [])])


SORTS = {'featured': ('-featured', '-date'), 'newest': ('-date',), 'price': ('price',), '-price': ('-price',),
         'rating': ('-rating', '-date')}


class Pages(PageNumberPagination):
    """Product lists always come a page at a time, however many there are."""

    page_size = 12


class ProductListAPIView(generics.ListAPIView):
    """Published products. Filters: category, min_price, max_price, in_stock, sort, page."""

    serializer_class = ProductSerializer
    permission_classes = [AllowAny]
    pagination_class = Pages

    def get_queryset(self):
        filters = ProductFilterSerializer(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        chosen = filters.validated_data
        products = public_products()
        if chosen.get('category'):  # with everything inside it
            slug = chosen['category']
            products = products.filter(Q(category__slug=slug) | Q(category__parent__slug=slug)
                                       | Q(category__parent__parent__slug=slug))
        for name, lookup in (('min_price', 'price__gte'), ('max_price', 'price__lte')):
            if chosen.get(name) not in (None, ''):
                products = products.filter(**{lookup: chosen[name]})
        if chosen.get('in_stock'):
            products = products.filter(in_stock=True)
        return products.order_by(*SORTS[chosen.get('sort', 'newest')], 'pk')


class ProductSearchAPIView(generics.ListAPIView):
    """Published products matching ?query= in the title, description or category; nothing for an empty search."""

    serializer_class = ProductSerializer
    permission_classes = [AllowAny]
    pagination_class = Pages

    def get_queryset(self):
        query = self.request.query_params.get('query', '').strip()
        if not query:
            return public_products().none()
        return public_products().filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(category__title__icontains=query)
            | Q(category__parent__title__icontains=query) | Q(category__parent__parent__title__icontains=query)
        ).order_by('-date', 'pk')


class ProductDetailAPIView(generics.RetrieveAPIView):
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'

    def get_queryset(self):
        return public_products()


def cart_lines(request, cart_id=None):
    """Only the named cart, and never lines that belong to somebody else's account."""
    owner = Q(user__isnull=True)
    if request.user.is_authenticated:
        owner |= Q(user=request.user)
    return Cart.objects.filter(owner, cart_id=cart_id or request.query_params.get('cart_id', ''))


class CartAPIView(generics.ListCreateAPIView):
    """List one cart (GET ?cart_id=) or add and update a line in it (POST). Guests welcome."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        return CartInputSerializer if self.request.method == 'POST' else CartSerializer

    def get_queryset(self):
        return cart_lines(self.request).select_related('product__category', 'product__vendor')

    @transaction.atomic
    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        user = request.user if request.user.is_authenticated else None
        line = Cart.objects.select_for_update().filter(cart_id=data['cart_id'], product=data['product']).first()
        if line and line.user and line.user != user:
            raise PermissionDenied('This cart belongs to another account.')
        created = line is None
        line = line or Cart(cart_id=data['cart_id'], product=data['product'])
        line.user = user
        line.qty = data['qty']
        for field in ('size', 'color', 'country'):
            setattr(line, field, data.get(field) or None)
        price_line(line, data['chosen_size'])
        line.save()
        return Response(
            {'message': 'Added to cart.' if created else 'Cart updated.'},
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class CartTotalsAPIView(generics.GenericAPIView):
    """Sums for one cart: GET ?cart_id="""

    authentication_classes = [JWTAuthentication]
    permission_classes = [AllowAny]
    serializer_class = serializers.Serializer

    def get(self, request):
        fields = ['subtotal', 'shipping_amount', 'tax_fee', 'service_fee', 'total']
        sums = cart_lines(request).aggregate(**{f'sum_{name}': Sum(name) for name in fields})
        return Response({name: f'{sums[f"sum_{name}"] or 0:.2f}' for name in fields})


class CartLineDeleteAPIView(generics.DestroyAPIView):
    """Remove one line: DELETE /cart/<id>/?cart_id="""

    authentication_classes = [JWTAuthentication]
    permission_classes = [AllowAny]

    def get_queryset(self):
        return cart_lines(self.request)  # a line outside your cart is simply "not found"


class CreateOrderAPIView(generics.GenericAPIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [AllowAny]
    serializer_class = OrderInputSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        details = dict(serializer.validated_data)
        cart_id = details.pop('cart_id')
        buyer = request.user if request.user.is_authenticated else None
        order = place_order(cart_lines(request, cart_id), buyer, cart_id, details)
        return Response({'message': 'Order created.', 'order_id': order.oid}, status=status.HTTP_201_CREATED)


def visible_orders(user):
    """A guest's order is open to whoever holds its unguessable ID, a member's only to that member."""
    owner = Q(buyer__isnull=True)
    if user.is_authenticated:
        owner |= Q(buyer=user)
    return CartOrder.objects.filter(owner)


def with_order_details(orders):
    """Everything the order serializer reads, fetched up front."""
    return orders.prefetch_related(
        'refunds', 'vendor', 'items__product__category', 'items__product__vendor', 'items__product__gallery',
        'items__product__specifications', 'items__product__sizes', 'items__product__colors',
        'items__product__reviews')


class CheckoutAPIView(generics.RetrieveAPIView):
    """One order: a guest's by its unguessable ID, a member's only for that member."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [AllowAny]
    serializer_class = CartOrderSerializer
    lookup_field = 'oid'

    def get_queryset(self):
        return with_order_details(visible_orders(self.request.user))


class CouponAPIView(generics.GenericAPIView):
    """Apply a vendor's coupon to an order: POST order_id, coupon_code."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [AllowAny]
    serializer_class = ApplyCouponSerializer
    throttle_classes = [ScopedRateThrottle]  # codes must not be guessable by trying many
    throttle_scope = 'coupon'

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        order = get_object_or_404(visible_orders(request.user), oid=data['order_id'])
        if apply_coupon(order, data['coupon_code']):
            return Response({'message': 'Coupon activated.', 'icon': 'success'})
        return Response({'message': 'A coupon is already applied.', 'icon': 'warning'})


class StripeCheckoutAPIView(generics.GenericAPIView):
    """Start paying for an order: POST, then send the shopper to the returned address."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [AllowAny]
    serializer_class = serializers.Serializer  # nothing is accepted from the browser

    def post(self, request, oid):
        return Response({'url': start_payment(get_object_or_404(visible_orders(request.user), oid=oid))})


class PaymentSuccessAPIView(generics.GenericAPIView):
    """Confirm a payment after the shopper returns from Stripe: POST order_id, session_id."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [AllowAny]
    serializer_class = VerifyPaymentSerializer
    messages = {
        'paid': 'Payment successful.',
        'already_paid': 'This order is already paid.',
        'unpaid': 'Your payment has not gone through.',
        'cancelled': 'This payment was cancelled.',
    }

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        order = get_object_or_404(visible_orders(request.user), oid=data['order_id'])
        result = verify_payment(order, data['session_id'])
        return Response({'status': result, 'message': self.messages[result]})


class MpesaAPIView(generics.GenericAPIView):
    """Send an M-Pesa prompt for an order: POST phone."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [AllowAny]
    serializer_class = MpesaSerializer
    throttle_classes = [ScopedRateThrottle]  # nobody should be able to flood a phone with prompts
    throttle_scope = 'mpesa'

    def post(self, request, oid):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = get_object_or_404(visible_orders(request.user), oid=oid)
        return Response({'status': start_mpesa(order, serializer.validated_data['phone'])})


class MpesaStatusAPIView(generics.GenericAPIView):
    """Ask Safaricom how the order's latest prompt went."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [AllowAny]
    serializer_class = serializers.Serializer

    def post(self, request, oid):
        return Response({'status': check_mpesa(get_object_or_404(visible_orders(request.user), oid=oid))})


class ReviewAPIView(generics.ListCreateAPIView):
    """Read a product's approved reviews, or (signed in) POST rating and review."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_serializer_class(self):
        return ReviewInputSerializer if self.request.method == 'POST' else ReviewSerializer

    def get_product(self):
        return get_object_or_404(Product.on_sale(), pk=self.kwargs['product_id'])

    def get_queryset(self):
        return self.get_product().reviews.filter(active=True).select_related('user__profile')

    def create(self, request, product_id):
        product = self.get_product()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if product.reviews.filter(user=request.user).exists():
            raise serializers.ValidationError({'review': 'You have already reviewed this product.'})
        product.reviews.create(user=request.user, **serializer.validated_data)  # inactive until approved
        return Response({'message': 'Thank you. Your review will appear once approved.'},
                        status=status.HTTP_201_CREATED)


class StripeWebhookAPIView(generics.GenericAPIView):
    """Stripe reports a finished payment, signed with the webhook secret."""

    authentication_classes = []
    permission_classes = [AllowAny]
    serializer_class = serializers.Serializer

    def post(self, request):
        if not settings.STRIPE_WEBHOOK_SECRET:
            return Response(status=status.HTTP_503_SERVICE_UNAVAILABLE)
        try:
            event = stripe.Webhook.construct_event(
                request.body, request.headers.get('Stripe-Signature', ''), settings.STRIPE_WEBHOOK_SECRET)
        except (ValueError, stripe.SignatureVerificationError):
            return Response(status=status.HTTP_400_BAD_REQUEST)
        if event.type == 'checkout.session.completed':
            session = event.data.object
            order = CartOrder.objects.filter(
                oid=session.client_reference_id, stripe_session_id=session.id,
                payment_status=CartOrder.PaymentStatus.PENDING).first()
            if order:
                verify_payment(order, session.id)  # asks Stripe again and checks the amount
        return Response({'received': True})


class MpesaCallbackAPIView(generics.GenericAPIView):
    """Safaricom reports an answer to a prompt. Unsigned, so it only makes us go and ask."""

    authentication_classes = []
    permission_classes = [AllowAny]
    serializer_class = serializers.Serializer

    def post(self, request):
        try:
            request_id = str(request.data['Body']['stkCallback']['CheckoutRequestID'])
        except (KeyError, TypeError):
            return Response(status=status.HTTP_400_BAD_REQUEST)
        order = CartOrder.objects.filter(
            mpesa_request_id=request_id, payment_status=CartOrder.PaymentStatus.PENDING).first() if request_id else None
        if order:
            check_mpesa(order)
        return Response({'ResultCode': 0, 'ResultDesc': 'Received'})


class FlashSaleAPIView(generics.GenericAPIView):
    """The sale ending soonest, with its products at their sale prices."""

    permission_classes = [AllowAny]
    serializer_class = serializers.Serializer

    def get(self, request):
        for sale in FlashSale.running():
            products = public_products().filter(flash_sales=sale, in_stock=True)[:12]
            if products:
                return Response({
                    'title': sale.title, 'percent': sale.percent,
                    # a duration, so a shopper's wrong clock cannot distort the countdown
                    'seconds_left': int((sale.ends - timezone.now()).total_seconds()),
                    'products': ProductSerializer(products, many=True, context=self.get_serializer_context()).data,
                })
        return Response({'title': None, 'products': []})
