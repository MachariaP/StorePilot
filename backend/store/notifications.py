"""In-app notifications. Create them here rather than building Notification objects by hand."""
from .models import Notification


def notify_paid(order):
    """Tell the buyer (guests have no account to tell) and the vendor of each line."""
    if order.buyer:
        Notification.objects.create(user=order.buyer, order=order)
    for item in order.items.select_related('vendor'):
        Notification.objects.create(vendor=item.vendor, order=order, order_item=item)
