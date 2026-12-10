"""The signed-in customer's own data. Who is asking always comes from the login token."""
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from rest_framework import generics, serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from store.models import CartOrder, Notification, Product, RefundRequest, Wishlist
from store.serializers import CartOrderSerializer, RefundInput, NotificationSerializer, WishlistSerializer
from store.views import with_order_details
from userauths.models import User


class Mine:
    permission_classes = [IsAuthenticated]

    @property
    def me(self):
        if getattr(self, 'swagger_fake_view', False):
            return User(pk=0)
        return self.request.user


class PaidOrders(Mine):
    serializer_class = CartOrderSerializer

    def get_queryset(self):
        return with_order_details(CartOrder.objects.filter(
            buyer=self.me,
            payment_status__in=[CartOrder.PaymentStatus.PAID, CartOrder.PaymentStatus.REFUNDED],
        ))


class OrderListAPIView(PaidOrders, generics.ListAPIView):
    pass


class OrderDetailAPIView(PaidOrders, generics.RetrieveAPIView):
    lookup_field = 'oid'


class RefundRequestAPIView(Mine, generics.GenericAPIView):
    """Ask to cancel or return one of my paid orders: POST reason."""

    serializer_class = RefundInput
    lookup_field = 'oid'

    def get_queryset(self):
        return CartOrder.objects.filter(buyer=self.me, payment_status=CartOrder.PaymentStatus.PAID)

    def post(self, request, oid):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = self.get_object()

        if order.refunds.filter(status=RefundRequest.Status.REQUESTED).exists():
            raise serializers.ValidationError({'reason': 'You already have a request waiting.'})

        order.refunds.create(**serializer.validated_data)

        if settings.CONTACT_EMAIL:
            transaction.on_commit(lambda: send_mail(
                f'Refund requested for order {order.oid}',
                'Decide it in the admin under Refund requests.',
                None,
                [settings.CONTACT_EMAIL],
            ), robust=True)

        return Response({'message': 'We have your request and will answer by email.'}, status=status.HTTP_201_CREATED)


class WishlistInputSerializer(serializers.Serializer):
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.on_sale(),
        source='product',
    )


class WishlistAPIView(Mine, generics.ListCreateAPIView):
    """List my wishlist, or POST product_id to add it. Post again to remove it."""

    def get_serializer_class(self):
        return WishlistInputSerializer if self.request.method == 'POST' else WishlistSerializer

    def get_queryset(self):
        return (
            Wishlist.objects
            .filter(
                user=self.me,
                product__status=Product.Status.PUBLISHED,
                product__vendor__active=True,
            )
            .select_related('product__category', 'product__vendor')
            .prefetch_related(
                'product__gallery',
                'product__specifications',
                'product__sizes',
                'product__colors',
                'product__reviews',
            )
        )

    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        wish, added = Wishlist.objects.get_or_create(
            user=request.user,
            **serializer.validated_data,
        )

        if added:
            return Response({'message': 'Added to your wishlist.'}, status=status.HTTP_201_CREATED)

        wish.delete()
        return Response({'message': 'Removed from your wishlist.'})


class CustomerNotificationSerializer(NotificationSerializer):
    oid = serializers.SerializerMethodField()

    class Meta(NotificationSerializer.Meta):
        fields = [*NotificationSerializer.Meta.fields, 'oid']

    def get_oid(self, notification):
        return notification.order.oid if notification.order else None


class NotificationListAPIView(Mine, generics.ListAPIView):
    """My unread notifications."""

    serializer_class = CustomerNotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(user=self.me, seen=False).select_related('order')


class NotificationSeenAPIView(Mine, generics.GenericAPIView):
    serializer_class = serializers.Serializer

    def get_queryset(self):
        return Notification.objects.filter(user=self.me)

    def post(self, request, pk):
        notification = self.get_object()
        notification.seen = True
        notification.save(update_fields=['seen'])
        return Response({'message': 'Marked as read.'})


class SummaryAPIView(Mine, generics.GenericAPIView):
    """The numbers beside the account menu."""

    serializer_class = serializers.Serializer

    def get(self, request):
        return Response({
            'orders': CartOrder.objects.filter(
                buyer=request.user,
                payment_status=CartOrder.PaymentStatus.PAID,
            ).count(),
            'wishlist': Wishlist.objects.filter(
                user=request.user,
                product__status=Product.Status.PUBLISHED,
                product__vendor__active=True,
            ).count(),
            'notifications': Notification.objects.filter(user=request.user, seen=False).count(),
        })
