"""When a coupon may still be used."""
from datetime import datetime

from django.db.models import Q

from .models import CartOrder
from .mpesa import EAT


def coupon_problem(coupon, order):
    """Why this order may not have the coupon, or None. Only paid orders count as uses."""
    # shortcut: uses are not reserved, so orders being paid at the same moment can pass a limit together
    if not coupon.active or (coupon.expires and coupon.expires < datetime.now(EAT).date()):
        return f'The coupon {coupon.code} has expired.'
    paid = CartOrder.objects.filter(payment_status=CartOrder.PaymentStatus.PAID, items__coupon=coupon)
    paid = paid.exclude(pk=order.pk).distinct()
    if coupon.max_uses and paid.count() >= coupon.max_uses:
        return f'The coupon {coupon.code} has been used up.'
    same_person = Q(email__iexact=order.email)
    if order.buyer_id:
        same_person |= Q(buyer=order.buyer_id)
    if paid.filter(same_person).exists():
        return f'You have already used the coupon {coupon.code}.'
    return None
