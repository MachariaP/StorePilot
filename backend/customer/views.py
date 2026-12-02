"""The signed-in customer's own data. Who is asking always comes from the login token."""
from rest_framework import generics, serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication

from store.models import CartOrder, Product, Wishlist
from store.serializers import CartOrderSerializer, WishlistSerializer
from store.views import with_order_details


class Mine:
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]


class PaidOrders(Mine):
    serializer_class = CartOrderSerializer

    def get_queryset(self):
        return with_order_details(CartOrder.objects.filter(
            buyer=self.request.user, payment_status=CartOrder.PaymentStatus.PAID))


class OrderListAPIView(PaidOrders, generics.ListAPIView):
    pass


class OrderDetailAPIView(PaidOrders, generics.RetrieveAPIView):
    lookup_field = 'oid'


class WishlistInputSerializer(serializers.Serializer):
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.filter(status=Product.Status.PUBLISHED), source='product')


class WishlistAPIView(Mine, generics.ListCreateAPIView):
    """List my wishlist, or POST product_id to add it (post again to remove it)."""

    def get_serializer_class(self):
        return WishlistInputSerializer if self.request.method == 'POST' else WishlistSerializer

    def get_queryset(self):
        return (Wishlist.objects.filter(user=self.request.user, product__status=Product.Status.PUBLISHED)
                .select_related('product__category', 'product__vendor')
                .prefetch_related('product__gallery', 'product__specifications', 'product__sizes',
                                  'product__colors', 'product__reviews'))

    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        wish, added = Wishlist.objects.get_or_create(user=request.user, **serializer.validated_data)
        if added:
            return Response({'message': 'Added to your wishlist.'}, status=status.HTTP_201_CREATED)
        wish.delete()
        return Response({'message': 'Removed from your wishlist.'})
