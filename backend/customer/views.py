"""The signed-in customer's own data. Who is asking always comes from the login token."""
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

from store.models import CartOrder
from store.serializers import CartOrderSerializer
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
