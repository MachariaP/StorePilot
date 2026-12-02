"""What the platform owes each shop. Nothing here moves money: staff send it and record the reference."""
from decimal import Decimal

from django.core.mail import send_mail
from django.db import transaction
from django.db.models import F, Sum
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from store.models import CartOrder, CartOrderItem

from .models import Payout, Vendor

# What a shop earns from a line: goods and shipping, less its own coupon. Tax and the fee are not its money
EARNED = F('subtotal') + F('shipping_amount') - F('saved')


def total(lines):
    return lines.aggregate(sum=Sum(EARNED))['sum'] or Decimal('0.00')


def lines_of(vendor):
    return CartOrderItem.objects.filter(vendor=vendor)


def ready(vendor):
    """Delivered, still paid for, and not yet in a payout."""
    return lines_of(vendor).filter(order__payment_status=CartOrder.PaymentStatus.PAID,
                                   delivery_status=CartOrderItem.Delivery.DELIVERED, payout__isnull=True)


def waiting(vendor):
    return lines_of(vendor).filter(order__payment_status=CartOrder.PaymentStatus.PAID, payout__isnull=True).exclude(
        delivery_status=CartOrderItem.Delivery.DELIVERED)


def to_recover(vendor):
    """Paid out to the shop, then refunded to the buyer."""
    return lines_of(vendor).filter(order__payment_status=CartOrder.PaymentStatus.REFUNDED,
                                   payout__isnull=False, recovered_in__isnull=True)


@transaction.atomic
def create_payout(vendor):
    Vendor.objects.select_for_update().get(pk=vendor.pk)  # two clicks must not pay the same lines twice
    due, back = list(ready(vendor).values_list('pk', flat=True)), list(to_recover(vendor).values_list('pk', flat=True))
    amount = total(CartOrderItem.objects.filter(pk__in=due)) - total(CartOrderItem.objects.filter(pk__in=back))
    if amount <= 0:
        raise ValidationError({'payout': 'Nothing is owed to this shop yet.'})
    payout = Payout.objects.create(vendor=vendor, amount=amount)
    CartOrderItem.objects.filter(pk__in=due).update(payout=payout)
    CartOrderItem.objects.filter(pk__in=back).update(recovered_in=payout)
    return payout


@transaction.atomic
def mark_sent(payout):
    payout = Payout.objects.select_for_update().get(pk=payout.pk)
    if payout.status == Payout.Status.PAID:
        raise ValidationError({'payout': 'Already recorded as sent.'})
    if not payout.reference.strip():
        raise ValidationError({'payout': 'Enter the transfer reference, and save first.'})
    payout.status, payout.paid_date = Payout.Status.PAID, timezone.now()
    payout.save(update_fields=['status', 'paid_date'])
    transaction.on_commit(lambda: send_mail(
        'Your StorePilot payout', f'Hello {payout.vendor.name},\n\nKSh {payout.amount} was sent to you, '
        f'reference {payout.reference}.', None, [payout.vendor.user.email]), robust=True)
