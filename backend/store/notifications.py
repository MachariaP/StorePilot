"""Telling people about orders. Create notifications here rather than building them by hand."""
from django.db import transaction

from .emails import send_order_confirmation, send_vendor_sale
from .models import Notification


def notify_paid(order):
    """Tell the buyer (guests have no account to tell) and the vendor of each line."""
    if order.buyer:
        Notification.objects.create(user=order.buyer, order=order)
    for item in order.items.select_related('vendor'):
        Notification.objects.create(vendor=item.vendor, order=order, order_item=item)
    # Sent after the payment is saved; a mail failure is logged and never undoes it
    # Lambdas, not partial: Django needs a function name to log the failure
    transaction.on_commit(lambda: send_order_confirmation(order), robust=True)
    for vendor in {item.vendor for item in order.items.select_related('vendor__user')}:
        transaction.on_commit(lambda vendor=vendor: send_vendor_sale(order, vendor), robust=True)
