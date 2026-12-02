"""The signed-in vendor's own shop. Which shop is always taken from the login, never from the address."""
from django.db.models import F, Sum
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication

from store.models import CartOrder, CartOrderItem, Product

# What a vendor earns from a line: goods and shipping, less their own coupon. Tax and the fee are not theirs
EARNED = F('subtotal') + F('shipping_amount') - F('saved')


class HasShop(IsAuthenticated):
    message = 'You do not have a shop.'

    def has_permission(self, request, view):
        return super().has_permission(request, view) and hasattr(request.user, 'vendor')


class MyShop:
    authentication_classes = [JWTAuthentication]
    permission_classes = [HasShop]

    @property
    def shop(self):
        return self.request.user.vendor

    def sales(self):
        return CartOrderItem.objects.filter(vendor=self.shop, order__payment_status=CartOrder.PaymentStatus.PAID)


def money(amount):
    return f'{amount or 0:.2f}'


class StatsAPIView(MyShop, generics.GenericAPIView):
    def get(self, request):
        return Response({
            'products': Product.objects.filter(vendor=self.shop).count(),
            'orders': self.sales().values('order').distinct().count(),
            'revenue': money(self.sales().aggregate(total=Sum(EARNED))['total']),
        })
