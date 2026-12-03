"""Test products, mostly with linked pictures, spread evenly over categories and shops. Easy to remove."""
import json
from datetime import timedelta
from decimal import Decimal
from io import BytesIO

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import ProtectedError
from django.utils import timezone
from django.utils.text import slugify
from PIL import Image, ImageDraw

from store.models import Category, FlashSale, Product, Specification
from userauths.models import User
from vendor.models import Vendor

from .seed_demo import person

DATA = settings.BASE_DIR / 'store' / 'demo_catalogue.json'
EXTRA_SHOPS = [('Grace Wambui', 'City Gadgets'), ('Peter Kariuki', 'Home and Style')]
PREFIX, CATEGORY_PREFIX = 'demo-cat-', 'demo-c-'
SALE_TITLE = 'Test flash sale'
SAFE_SIZES = {'small': (360, 260), 'medium': (340, 360), 'large': (380, 440), 'tall': (300, 500)}


def safe_picture(size):
    """A drawn safe, because no free photo of one was found."""
    path = f'products/demo-safe-{size}.png'
    if default_storage.exists(path):
        return path
    width, height = SAFE_SIZES[size]
    left, top = (600 - width) // 2, (560 - height) // 2
    image = Image.new('RGB', (600, 600), '#f1f1f1')
    draw = ImageDraw.Draw(image)
    for x in (left + 30, left + width - 70):
        draw.rectangle((x, top + height, x + 40, top + height + 18), fill='#212121')
    draw.rounded_rectangle((left, top, left + width, top + height), 18, fill='#37474f')
    draw.rounded_rectangle((left + 22, top + 22, left + width - 22, top + height - 22), 10, fill='#546e7a',
                           outline='#263238', width=4)
    x, y = left + width // 2, top + height // 2
    draw.ellipse((x - 55, y - 55, x + 55, y + 55), fill='#cfd8dc', outline='#263238', width=5)
    draw.line((x, y, x, y - 45), fill='#263238', width=7)
    draw.rounded_rectangle((x + 75, y - 45, x + 93, y + 45), 8, fill='#cfd8dc')
    draw.text((300, 588), 'Drawn test picture', fill='#212121', anchor='mm', font_size=18)
    data = BytesIO()
    image.save(data, 'PNG')
    return default_storage.save(path, ContentFile(data.getvalue()))


class Command(BaseCommand):
    help = 'Add test products and sub-categories, 10 products per category (development only); --remove takes them away.'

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
        # Categories already loaded are left alone, so new ones can be added to an existing catalogue
        new = {title: items for title, items in data['categories'].items()
               if not Product.objects.filter(slug__regex=rf'^{PREFIX}{slugify(title)}-[0-9]+$').exists()}
        if not new:
            self.file_into_subcategories(data)
            self.stdout.write('The test catalogue is already there; nothing added.')
            return
        shops = list(Vendor.objects.filter(active=True).order_by('pk')[:2])
        for owner, name in EXTRA_SHOPS:
            user = User.objects.filter(username='demo_' + owner.lower().replace(' ', '_')).first() or person(owner)
            shops.append(Vendor.objects.get_or_create(user=user, defaults={'name': name, 'active': True})[0])

        start = number = Product.objects.filter(slug__startswith=PREFIX).count()
        for title, items in new.items():
            category = (Category.objects.filter(title=title, parent=None).first()
                        or Category.objects.create(title=title, slug=CATEGORY_PREFIX + slugify(title)))
            seen = {}
            for index, item in enumerate(items):
                image = safe_picture(item['drawn']) if 'drawn' in item else item['image']
                if index == 0:
                    category.image = image
                    category.save()
                seen[item['noun']] = seen.get(item['noun'], 0) + 1
                name = f"{['Classic', 'Premium', 'Everyday', 'Compact'][(seen[item['noun']] - 1) % 4]} {item['noun']}"
                step = 0 if 'title' in item else seen[item['noun']] - 1  # items with their own name keep their price
                price = Decimal(item['price'] * (10 + 4 * step) // 10)
                name = item.get('title', name)
                product = Product.objects.create(
                    title=name, slug=f'{PREFIX}{slugify(title)}-{index}', category=category,
                    vendor=shops[number % len(shops)], price=price, shipping_amount=Decimal(150),
                    old_price=(price * Decimal('1.25')).quantize(Decimal('1')) if number % 3 == 0 else Decimal(0),
                    stock_qty=5 + number % 40, featured=index == 0, status='published', image=image,
                    description=item.get('description', f'Test product for trying out StorePilot. {name}.'))
                Specification.objects.create(product=product, title='Note', content='Test data, not for sale')
                number += 1
        for slug, item in data['existing'].items():
            Product.objects.filter(slug=slug).update(image=item['image'])
        self.file_into_subcategories(data)
        self.stdout.write(self.style.SUCCESS(f'Added {number - start} products in {len(new)} categories.'))

    def file_into_subcategories(self, data):
        """Make the headings and links of each menu, and move test products from the top category into them."""
        for title, headings in data['groups'].items():
            top = Category.objects.filter(title=title, parent=None).first()
            if not top:
                continue
            for heading, links in headings.items():
                group = self.inside(top, title, heading)
                for noun, label in links:
                    leaf = self.inside(group, title, label)
                    slugs = [f'{PREFIX}{slugify(title)}-{index}'
                             for index, item in enumerate(data['categories'][title]) if item['noun'] == noun]
                    Product.objects.filter(slug__in=slugs, category=top).update(category=leaf)
                    picture = Product.objects.filter(category=leaf).values_list('image', flat=True).first()
                    for category in (leaf, group):
                        if picture and str(category.image) == 'category.jpg':
                            category.image = picture
                            category.save()

    def inside(self, parent, title, name):
        return Category.objects.get_or_create(
            slug=f'{CATEGORY_PREFIX}{slugify(title)}-{slugify(name)}', defaults={'title': name, 'parent': parent})[0]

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
                while product.category and product.category.parent:  # so the test menus can go
                    product.category = product.category.parent
                product.save()
                kept += 1
        for category in sorted(Category.objects.all(), key=lambda item: -item.depth()):  # insides first
            if category.slug.startswith(CATEGORY_PREFIX):
                if not (Product.objects.filter(category=category).exists() or category.subcategories.exists()):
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
