"""Cart pricing. Every amount comes from the database, never from the browser."""
from decimal import ROUND_HALF_UP, Decimal

from django.conf import settings

from .models import Tax
from .offers import percents, reduced


def round_money(amount):
    return amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def unit_price(product, size=None):
    """What one costs right now, any running sale included."""
    price = size.price if size and size.price > 0 else product.price
    percent = percents().get(product.pk)
    return reduced(price, percent) if percent else price


def price_line(line, size=None):
    """Fill in the amounts of a cart line from its product, chosen size and quantity."""
    product = line.product
    line.price = unit_price(product, size)
    line.subtotal = round_money(line.price * line.qty)
    line.shipping_amount = round_money(product.shipping_amount * line.qty)
    tax = Tax.objects.filter(active=True, country__iexact=line.country or '').first()
    line.tax_fee = round_money(line.subtotal * Decimal(tax.rate if tax else 0) / 100)
    line.service_fee = round_money(line.subtotal * Decimal(settings.SERVICE_FEE_PERCENT) / 100)
    line.total = line.subtotal + line.shipping_amount + line.service_fee + line.tax_fee
