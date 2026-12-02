from django.db import transaction
from django.db.models import Q
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication

from .cart import price_line
from .models import Cart, Category, Product
from .serializers import CartInputSerializer, CartSerializer, CategorySerializer, ProductSerializer


def public_products():
    """Only published products, with everything the serializer reads."""
    return (Product.objects.filter(status=Product.Status.PUBLISHED)
            .select_related('category', 'vendor')
            .prefetch_related('gallery', 'specifications', 'sizes', 'colors', 'reviews'))


class CategoryListAPIView(generics.ListAPIView):
    queryset = Category.objects.filter(active=True)
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]


class ProductListAPIView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return public_products()


class ProductDetailAPIView(generics.RetrieveAPIView):
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'

    def get_queryset(self):
        return public_products()


class CartAPIView(generics.ListCreateAPIView):
    """List one cart (GET ?cart_id=) or add and update a line in it (POST). Guests welcome."""

    authentication_classes = [JWTAuthentication]
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        return CartInputSerializer if self.request.method == 'POST' else CartSerializer

    def get_queryset(self):
        # Only the named cart, and never lines that belong to somebody else's account
        owner = Q(user__isnull=True)
        if self.request.user.is_authenticated:
            owner |= Q(user=self.request.user)
        cart_id = self.request.query_params.get('cart_id', '')
        return Cart.objects.filter(owner, cart_id=cart_id).select_related('product__category', 'product__vendor')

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
