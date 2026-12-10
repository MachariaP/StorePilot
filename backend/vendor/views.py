"""The signed-in vendor's own shop. Which shop is always taken from the login, never from the address."""
from datetime import timedelta

from django.db import transaction
from django.db.models import Count, Prefetch, ProtectedError, Q, Sum
from django.db.models.functions import TruncMonth
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from store.models import CartOrder, CartOrderItem, Coupon, Notification, Product, Review
from store.serializers import ProductSerializer, VendorSerializer
from store.views import Pages, public_products
from userauths.cookies import set_auth_cookies
from userauths.serializers import MyTokenObtainPairSerializer, RegisterSerializer, user_payload

from .delivery import update_delivery
from .models import Vendor
from .payouts import EARNED, ready, to_recover, total, waiting
from .phone import check_code, send_code, use_code
from .serializers import (
    DeliveryInput,
    PhoneCodeSerializer,
    PhoneSerializer,
    ProductInputSerializer,
    ShopSerializer,
    VendorCouponSerializer,
    VendorNotificationSerializer,
    VendorOrderSerializer,
    VendorProductSerializer,
    VendorReviewSerializer,
)


class HasShop(IsAuthenticated):
    message = 'You do not have a shop.'

    def has_permission(self, request, view):
        return super().has_permission(request, view) and hasattr(request.user, 'vendor')


class MyShop:
    permission_classes = [HasShop]

    @property
    def shop(self):
        if getattr(self, 'swagger_fake_view', False):
            return Vendor(pk=0)
        return self.request.user.vendor

    def sales(self):
        return CartOrderItem.objects.filter(vendor=self.shop, order__payment_status=CartOrder.PaymentStatus.PAID)


def money(amount):
    return f'{amount or 0:.2f}'


class StatsAPIView(MyShop, generics.GenericAPIView):
    serializer_class = serializers.Serializer

    def get(self, request):
        return Response({
            'products': Product.objects.filter(vendor=self.shop).count(),
            'orders': self.sales().values('order').distinct().count(),
            'revenue': money(self.sales().aggregate(total=Sum(EARNED))['total']),
        })


def by_month(queryset, **totals):
    """[{'month': '2026-12', ...totals}] oldest first."""
    rows = queryset.annotate(month=TruncMonth('date')).values('month').annotate(**totals).order_by('month')
    return [{**row, 'month': row['month'].strftime('%Y-%m')} for row in rows]


class ChartsAPIView(MyShop, generics.GenericAPIView):
    serializer_class = serializers.Serializer

    def get(self, request):
        return Response({
            'orders': by_month(self.sales(), count=Count('order', distinct=True)),
            'products': by_month(Product.objects.filter(vendor=self.shop), count=Count('id')),
        })


class ProductListAPIView(MyShop, generics.ListCreateAPIView):
    """All of my products, drafts included; POST a form to add one."""

    def get_serializer_class(self):
        return ProductInputSerializer if self.request.method == 'POST' else VendorProductSerializer

    def perform_create(self, serializer):
        serializer.save(vendor=self.shop)

    def get_queryset(self):
        products = (
            Product.objects
            .filter(vendor=self.shop)
            .select_related('category', 'vendor')
            .prefetch_related('gallery', 'specifications', 'sizes', 'colors', 'reviews')
        )
        status_filter = self.request.query_params.get('status')
        paid = Q(cartorderitem__order__payment_status=CartOrder.PaymentStatus.PAID)
        products = products.annotate(
            orders=Count('cartorderitem__order', filter=paid, distinct=True),
        ).order_by('-date')
        return products.filter(status=status_filter) if status_filter else products


class ProductDetailAPIView(MyShop, generics.RetrieveUpdateDestroyAPIView):
    """Read, PATCH or DELETE one of my products."""

    lookup_field = 'pid'
    http_method_names = ['get', 'patch', 'delete', 'head', 'options']

    def perform_destroy(self, product):
        try:
            product.delete()
        except ProtectedError:
            raise serializers.ValidationError(
                {'product': 'This product has orders and cannot be deleted. Set its status to Disabled instead.'},
            )

    def get_serializer_class(self):
        return ProductInputSerializer if self.request.method == 'PATCH' else VendorProductSerializer

    def get_queryset(self):
        return (
            Product.objects
            .filter(vendor=self.shop)
            .select_related('category', 'vendor')
            .prefetch_related('gallery', 'specifications', 'sizes', 'colors', 'reviews')
        )


class MyOrders(MyShop):
    serializer_class = VendorOrderSerializer

    def get_queryset(self):
        mine = CartOrderItem.objects.filter(vendor=self.shop).select_related('product')
        return (
            CartOrder.objects
            .filter(pk__in=self.sales().values('order'))
            .prefetch_related(Prefetch('items', queryset=mine, to_attr='my_items'))
        )


class OrderListAPIView(MyOrders, generics.ListAPIView):
    pass


class OrderDetailAPIView(MyOrders, generics.RetrieveAPIView):
    """Read one sale, or PATCH how its delivery is going."""

    lookup_field = 'oid'

    def patch(self, request, oid):
        changes = DeliveryInput(data=request.data)
        changes.is_valid(raise_exception=True)
        update_delivery(self.get_object(), self.shop, changes.validated_data)
        return self.retrieve(request, oid=oid)


class RevenueAPIView(MyShop, generics.GenericAPIView):
    serializer_class = serializers.Serializer

    def get(self, request):
        return Response({'revenue': money(self.sales().aggregate(total=Sum(EARNED))['total'])})


class EarningsAPIView(MyShop, generics.GenericAPIView):
    serializer_class = serializers.Serializer

    def get(self, request):
        recent = self.sales().filter(date__gte=timezone.now() - timedelta(days=30))
        months = by_month(self.sales(), sales=Sum('qty'), earned=Sum(EARNED))

        return Response({
            'last_30_days': money(recent.aggregate(total=Sum(EARNED))['total']),
            'total': money(self.sales().aggregate(total=Sum(EARNED))['total']),
            'months': [
                {'month': row['month'], 'sales': row['sales'], 'total': money(row['earned'])}
                for row in reversed(months)
            ],
        })


class MyReviews(MyShop):
    serializer_class = VendorReviewSerializer

    def get_queryset(self):
        return Review.objects.filter(product__vendor=self.shop).select_related('product', 'user__profile')


class ReviewListAPIView(MyReviews, generics.ListAPIView):
    pass


class ReviewDetailAPIView(MyReviews, generics.RetrieveUpdateAPIView):
    """Read one review of my products, or PATCH a reply."""

    http_method_names = ['get', 'patch', 'head', 'options']


class MyCoupons(MyShop):
    serializer_class = VendorCouponSerializer

    def get_queryset(self):
        return Coupon.objects.filter(vendor=self.shop)


class CouponListAPIView(MyCoupons, generics.ListCreateAPIView):
    def perform_create(self, serializer):
        serializer.save(vendor=self.shop)


class CouponDetailAPIView(MyCoupons, generics.RetrieveUpdateDestroyAPIView):
    pass


class NotificationListAPIView(MyShop, generics.GenericAPIView):
    """Counts of my notifications, with the unread ones."""

    serializer_class = serializers.Serializer

    def get(self, request):
        mine = Notification.objects.filter(vendor=self.shop)
        unread = mine.filter(seen=False).select_related('order', 'order_item__product')
        total_count = mine.count()

        return Response({
            'total': total_count,
            'unread': len(unread),
            'read': total_count - len(unread),
            'notifications': VendorNotificationSerializer(unread, many=True).data,
        })


class NotificationSeenAPIView(MyShop, generics.GenericAPIView):
    serializer_class = serializers.Serializer

    def get_queryset(self):
        return Notification.objects.filter(vendor=self.shop)

    def post(self, request, pk):
        notification = self.get_object()
        notification.seen = True
        notification.save(update_fields=['seen'])
        return Response({'message': 'Marked as read.'})


class ShopSettingsAPIView(MyShop, generics.RetrieveUpdateAPIView):
    """Read or PATCH my shop."""

    serializer_class = ShopSerializer
    http_method_names = ['get', 'patch', 'head', 'options']

    def get_object(self):
        return self.shop


class ShopAPIView(generics.RetrieveAPIView):
    """An approved shop as the public sees it."""

    queryset = Vendor.objects.filter(active=True)
    serializer_class = VendorSerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'


class ShopProductsAPIView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]
    pagination_class = Pages

    def get_queryset(self):
        shop = get_object_or_404(Vendor, slug=self.kwargs['slug'], active=True)
        return public_products().filter(vendor=shop).order_by('-date', 'pk')


class ShopCodeAPIView(generics.GenericAPIView):
    """Text a seller code to a phone: POST phone."""

    permission_classes = [AllowAny]
    serializer_class = PhoneSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'sms'

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        send_code(serializer.validated_data['phone'])
        return Response({'message': 'We sent a code to your phone.'})


class ShopRegisterAPIView(generics.GenericAPIView):
    """
    Open a shop with a code sent to your phone. Without a login, this also makes the seller's account.
    On success the browser is given fresh session cookies that include the new vendor id.
    """

    permission_classes = [AllowAny]
    serializer_class = ShopSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'register'

    def post(self, request):
        user = request.user if request.user.is_authenticated else None

        if user and Vendor.objects.filter(user=user).exists():
            raise serializers.ValidationError({'detail': 'You already have a shop.'})

        proof = PhoneCodeSerializer(data=request.data)
        proof.is_valid(raise_exception=True)

        phone = proof.validated_data['phone']
        shop = self.get_serializer(data=request.data)
        forms = [shop]

        if not user:
            fields = {name: request.data.get(name, '') for name in ('full_name', 'email', 'password', 'password2')}
            forms.append(RegisterSerializer(data={**fields, 'phone': phone}))

        errors = {}

        for form in forms:
            if not form.is_valid():
                errors.update(form.errors)

        if errors:
            raise serializers.ValidationError(errors)

        sent = check_code(phone, proof.validated_data['code'])

        if Vendor.objects.filter(verified_phone=phone).exists():
            raise serializers.ValidationError({'phone': ['This number already has a shop.']})

        with transaction.atomic():
            use_code(sent)
            user = user or forms[1].save()
            shop.save(user=user, verified_phone=phone, mobile=shop.validated_data.get('mobile') or phone)

        refresh = MyTokenObtainPairSerializer.get_token(user)
        response = Response(
            {'message': 'Your shop was created and is waiting for approval.', 'user': user_payload(user)},
            status=status.HTTP_201_CREATED,
        )
        return set_auth_cookies(
            response=response,
            access_token=str(refresh.access_token),
            refresh_token=str(refresh),
            remember_me=True,
        )


class PayoutListAPIView(MyShop, generics.GenericAPIView):
    """What I am owed and what has been sent."""

    serializer_class = serializers.Serializer

    def get(self, request):
        sent = self.shop.payouts.all()

        return Response({
            'waiting': money(total(waiting(self.shop))),
            'ready': money(total(ready(self.shop)) - total(to_recover(self.shop))),
            'history': [
                {
                    'id': p.id,
                    'amount': money(p.amount),
                    'status': p.status,
                    'reference': p.reference,
                    'date': p.date,
                }
                for p in sent
            ],
        })
