from django.db import transaction
from rest_framework.exceptions import ValidationError

from store.emails import send_shipped
from store.models import CartOrder, CartOrderItem


@transaction.atomic
def update_delivery(order, shop, changes):
    """Move one shop's lines of a paid order along. The order is fulfilled once every line is delivered."""
    order = CartOrder.objects.select_for_update().get(pk=order.pk)
    if order.order_status == CartOrder.OrderStatus.CANCELLED:
        raise ValidationError({'order': 'This order was cancelled.'})
    lines = CartOrderItem.objects.filter(order=order, vendor=shop)
    newly_shipped = (changes['delivery_status'] == CartOrderItem.Delivery.SHIPPED
                     and lines.filter(delivery_status=CartOrderItem.Delivery.PENDING).exists())
    lines.update(**changes)
    waiting = order.items.exclude(delivery_status=CartOrderItem.Delivery.DELIVERED).exists()
    order.order_status = CartOrder.OrderStatus.PENDING if waiting else CartOrder.OrderStatus.FULFILLED
    order.save(update_fields=['order_status'])
    if newly_shipped:
        transaction.on_commit(lambda: send_shipped(order, shop), robust=True)
