"""100 test products with linked pictures, spread evenly over categories and shops. Easy to remove."""
import json
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import ProtectedError
from django.utils import timezone

from store.models import Category, FlashSale, Product, Specification
from userauths.models import User
from vendor.models import Vendor

from .seed_demo import person

DATA = settings.BASE_DIR / 'store' / 'demo_catalogue.json'
EXTRA_SHOPS = [('Grace Wambui', 'City Gadgets'), ('Peter Kariuki', 'Home and Style')]
PREFIX, CATEGORY_PREFIX = 'demo-cat-', 'demo-c-'
SALE_TITLE = 'Test flash sale'


class Command(BaseCommand):
    help = 'Add 100 test products with linked pictures (development only); --remove takes them away.'

    def add_arguments(self, parser):
        parser.add_argument('--remove', action='store_true')
        parser.add_argument('--sale', type=int, metavar='HOURS', help='Start a test flash sale lasting this long')

    @transaction.atomic
    def handle(self, *args, remove=False, sale=None, **options):
        if not settings.DEBUG:
            raise CommandError('Refusing to change test data while DEBUG is off.')
        data = json.loads(DATA.read_text())
        if remove:
            return self.remove(data)
        if sale:
            return self.start_sale(sale)
        if Product.objects.filter(slug__startswith=PREFIX).exists():
            self.stdout.write('The test catalogue is already there; nothing added.')
            return
        shops = list(Vendor.objects.filter(active=True).order_by('pk')[:2])
        for owner, name in EXTRA_SHOPS:
            user = User.objects.filter(username='demo_' + owner.lower().replace(' ', '_')).first() or person(owner)
            shops.append(Vendor.objects.get_or_create(user=user, defaults={'name': name, 'active': True})[0])

        number = 0
        for title, items in data['categories'].items():
            category = (Category.objects.filter(title=title).first()
                        or Category.objects.create(title=title, slug=CATEGORY_PREFIX + title.lower()))
            category.image = items[0]['image']
            category.save()
            seen = {}
            for index, item in enumerate(items):
                seen[item['noun']] = seen.get(item['noun'], 0) + 1
                name = f"{['Classic', 'Premium', 'Everyday', 'Compact'][(seen[item['noun']] - 1) % 4]} {item['noun']}"
                price = Decimal(item['price'] * (10 + 4 * (seen[item['noun']] - 1)) // 10)
                product = Product.objects.create(
                    title=name, slug=f'{PREFIX}{title.lower()}-{index}', category=category,
                    vendor=shops[number % len(shops)], price=price, shipping_amount=Decimal(150),
                    old_price=(price * Decimal('1.25')).quantize(Decimal('1')) if number % 3 == 0 else Decimal(0),
                    stock_qty=5 + number % 40, featured=index == 0, status='published', image=item['image'],
                    description=f'Test product for trying out StorePilot. {name}.')
                Specification.objects.create(product=product, title='Note', content='Test data, not for sale')
                number += 1
        for slug, item in data['existing'].items():
            Product.objects.filter(slug=slug).update(image=item['image'])
        self.stdout.write(self.style.SUCCESS(f'Added {number} products in {len(data["categories"])} categories.'))

    def start_sale(self, hours):
        products = Product.objects.filter(slug__startswith=PREFIX, featured=True, vendor__active=True)[:10]
        if not products:
            raise CommandError('Load the test catalogue first.')
        FlashSale.objects.filter(title=SALE_TITLE).delete()
        now = timezone.now()
        FlashSale.objects.create(title=SALE_TITLE, percent=30, starts=now,
                                 ends=now + timedelta(hours=hours)).products.set(products)
        self.stdout.write(self.style.SUCCESS(f'Started a {hours} hour test sale on {len(products)} products.'))

    def remove(self, data):
        FlashSale.objects.filter(title=SALE_TITLE).delete()
        removed = kept = 0
        for product in Product.objects.filter(slug__startswith=PREFIX):
            try:
                with transaction.atomic():
                    product.delete()
                removed += 1
            except ProtectedError:  # it was bought during testing, and order records stay
                product.status = Product.Status.DISABLED
                product.save()
                kept += 1
        for category in Category.objects.all():
            if category.slug.startswith(CATEGORY_PREFIX):
                if not Product.objects.filter(category=category).exists():
                    category.delete()
            elif str(category.image).startswith('https://'):
                category.image = f'category/{category.slug}.png'
                category.save()
        for slug in data['existing']:
            Product.objects.filter(slug=slug).update(image=f'products/{slug}.png')
        for owner, _ in EXTRA_SHOPS:
            user = User.objects.filter(username='demo_' + owner.lower().replace(' ', '_')).first()
            if user and not Product.objects.filter(vendor__user=user).exists():
                user.delete()
        self.stdout.write(f'Removed {removed} products; disabled {kept} that have orders.')
