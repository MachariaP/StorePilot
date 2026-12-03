"""Turning a cart into an order. Everything is priced again at this moment."""
from decimal import Decimal

from django.db import transaction
from rest_framework.exceptions import ValidationError

from .cart import price_line, round_money
from .coupons import coupon_problem
from .models import CartOrder, CartOrderItem, Coupon, Product
from .payments import close_session

AMOUNTS = ['subtotal', 'shipping_amount', 'tax_fee', 'service_fee', 'total']


def _fresh_line(line, country):
    """The cart line at today's price and the delivery country's tax, if it can still be sold."""
    product = line.product
    if product.status != Product.Status.PUBLISHED or not product.vendor.active:
        raise ValidationError({'cart': f'{product.title} is no longer available.'})
    if line.qty > product.stock_qty:
        raise ValidationError({'cart': f'Only {product.stock_qty} of {product.title} left.'})
    size = product.sizes.filter(name=line.size).first() if line.size else None
    if (line.size and not size) or (line.color and not product.colors.filter(name=line.color).exists()):
        raise ValidationError({'cart': f'An option chosen for {product.title} is no longer offered.'})
    line.country = country
    price_line(line, size)
    line.save()
    return line


@transaction.atomic
def place_order(lines, buyer, cart_id, details):
    lines = [_fresh_line(line, details['country']) for line in lines.select_related('product__vendor')]
    if not lines:
        raise ValidationError({'cart': 'Your cart is empty.'})
    # Submitting again before paying updates the same draft instead of piling up orders
    order = (CartOrder.objects.select_for_update()
             .filter(cart_id=cart_id, buyer=buyer, payment_status=CartOrder.PaymentStatus.PENDING)
             .first()) or CartOrder(cart_id=cart_id, buyer=buyer)
    close_session(order)
    for field, value in details.items():
        setattr(order, field, value)
    for name in AMOUNTS:
        setattr(order, name, sum((getattr(line, name) for line in lines), Decimal('0.00')))
    order.initial_total = order.total
    order.saved = Decimal('0.00')
    order.save()
    order.items.all().delete()
    for line in lines:
        CartOrderItem.objects.create(
            order=order, product=line.product, vendor=line.product.vendor, qty=line.qty,
            color=line.color, size=line.size, price=line.price, initial_total=line.total,
            **{name: getattr(line, name) for name in AMOUNTS},
        )
    order.vendor.set({line.product.vendor for line in lines})
    return order


@transaction.atomic
def apply_coupon(order, code):
    """Take a vendor's percentage off the goods that vendor sells in this unpaid order.

    One coupon per line. Returns False if every line it could discount already has one.
    """
    order = CartOrder.objects.select_for_update().get(pk=order.pk)
    if order.payment_status != CartOrder.PaymentStatus.PENDING:
        raise ValidationError({'coupon_code': 'This order can no longer be changed.'})
    coupons = {c.vendor_id: c for c in Coupon.objects.filter(code=code, active=True)}
    if not coupons:
        raise ValidationError({'coupon_code': 'Coupon does not exist.'})
    problems = {vendor: coupon_problem(coupon, order) for vendor, coupon in coupons.items()}
    coupons = {vendor: coupon for vendor, coupon in coupons.items() if not problems[vendor]}
    if not coupons:
        raise ValidationError({'coupon_code': next(iter(problems.values()))})
    lines = list(order.items.filter(vendor__in=coupons))
    if not lines:
        raise ValidationError({'coupon_code': 'This coupon does not apply to anything in your order.'})
    lines = [line for line in lines if not line.coupon.exists()]
    if lines:
        close_session(order)
    for line in lines:
        # Off the goods only: shipping, tax and fees stay as they are
        discount = round_money(line.subtotal * coupons[line.vendor_id].discount / 100)
        line.total -= discount
        line.saved += discount
        line.save()
        line.coupon.add(coupons[line.vendor_id])
        order.total -= discount
        order.saved += discount
    order.save()
    return bool(lines)
