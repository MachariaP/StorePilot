"""What a running flash sale does to a price. Used both to show prices and to charge them."""
from decimal import ROUND_HALF_UP, Decimal

from .models import FlashSale


def percents():
    """{product id: percent off} for sales running now; the best one wins."""
    best = {}
    for sale in FlashSale.running().prefetch_related('products'):
        for product in sale.products.all():
            best[product.pk] = max(sale.percent, best.get(product.pk, 0))
    return best


def reduced(price, percent):
    return (Decimal(price) * (100 - percent) / 100).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
