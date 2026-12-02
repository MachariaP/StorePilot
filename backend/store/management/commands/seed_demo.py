"""Fill a development database with demo shops, products and sales, centred on one superuser."""
from datetime import timedelta
from decimal import Decimal
from io import BytesIO

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from PIL import Image, ImageDraw

from store.cart import price_line
from store.models import (Cart, CartOrder, CartOrderItem, Category, Color, Coupon, Notification, Product,
                          ProductFaq, Review, Size, Specification, Tax, Wishlist)
from userauths.models import User
from vendor.models import Vendor

# title, category, shop (0 is the superuser's), price, stock, status
PRODUCTS = [
    ('Ceramic Mug', 'Home', 0, 850, 40, 'published'),
    ('Sisal Basket', 'Home', 0, 1800, 12, 'published'),
    ('Leather Wallet', 'Fashion', 0, 2400, 25, 'published'),
    ('Kikoy Scarf', 'Fashion', 0, 1200, 0, 'published'),
    ('Desk Lamp', 'Electronics', 0, 3500, 8, 'draft'),
    ('Wireless Earbuds', 'Electronics', 1, 4200, 30, 'published'),
    ('Power Bank', 'Electronics', 1, 2600, 18, 'published'),
    ('Maasai Sandals', 'Fashion', 2, 1500, 22, 'published'),
    ('Coffee Beans 500g', 'Home', 2, 950, 60, 'published'),
]
COLOURS = {'Home': ('#8d6e63', '#d7ccc8'), 'Fashion': ('#ad1457', '#f8bbd0'), 'Electronics': ('#1565c0', '#bbdefb')}


def picture(path, label, colours):
    """A plain labelled square, so nothing shows as a broken image."""
    if default_storage.exists(path):
        return path
    image = Image.new('RGB', (600, 600), colours[1])
    draw = ImageDraw.Draw(image)
    draw.rectangle((100, 100, 500, 500), fill=colours[0])
    draw.text((300, 540), label, fill='black', anchor='mm', font_size=32)
    data = BytesIO()
    image.save(data, 'PNG' if path.endswith('png') else 'JPEG')
    return default_storage.save(path, ContentFile(data.getvalue()))


def person(name):
    username = 'demo_' + name.lower().replace(' ', '_')
    # No password: these accounts exist to own data and cannot be logged into
    user = User(username=username, email=f'{username}@demo.example.test', full_name=name)
    user.set_unusable_password()
    user.save()
    return user


class Command(BaseCommand):
    help = 'Add demo data around a superuser (development only).'

    def add_arguments(self, parser):
        parser.add_argument('--email', help='Which superuser, if there is more than one')

    @transaction.atomic
    def handle(self, *args, email=None, **options):
        if not settings.DEBUG:
            raise CommandError('Refusing to add demo data while DEBUG is off.')
        admins = User.objects.filter(is_superuser=True)
        admins = admins.filter(email=email) if email else admins
        if admins.count() != 1:
            raise CommandError('Create one superuser first, or choose it with --email.')
        admin = admins.get()
        if Product.objects.filter(slug__startswith='demo-').exists():
            self.stdout.write('Demo data is already there; nothing added.')
            return

        for path in ('default/default-user.jpg', 'vendor.jpg', 'category.jpg', 'product.jpg'):
            picture(path, 'StorePilot', ('#6c757d', '#e9ecef'))
        categories = {name: Category.objects.create(
            title=name, slug=f'demo-{name.lower()}', image=picture(f'category/demo-{name.lower()}.png', name, colours))
            for name, colours in COLOURS.items()}

        mine = getattr(admin, 'vendor', None) or Vendor.objects.create(
            user=admin, name='StorePilot Demo Shop', description='Your own shop, filled with demo data.', active=True)
        shops = [mine] + [Vendor.objects.create(user=person(owner), name=name, active=active)
                          for owner, name, active in (('Brian Otieno', 'Tech Corner', True),
                                                      ('Wanjiru Kamau', 'Market Finds', False))]
        tax = Tax.objects.filter(country__iexact='Kenya').first() or Tax.objects.create(country='Kenya', rate=16)

        products = []
        for number, (title, category, shop, price, stock, status) in enumerate(PRODUCTS):
            slug = 'demo-' + title.lower().replace(' ', '-')
            product = Product.objects.create(
                title=title, slug=slug, category=categories[category], vendor=shops[shop], price=Decimal(price),
                old_price=price + 300 if number % 2 == 0 else 0, shipping_amount=Decimal(150), stock_qty=stock,
                status=status, description=f'Demo product: {title}.',
                image=picture(f'products/{slug}.png', title, COLOURS[category]))
            Specification.objects.create(product=product, title='Origin', content='Kenya')
            if category == 'Fashion':
                Size.objects.create(product=product, name='M', price=Decimal(0))
                Size.objects.create(product=product, name='L', price=price + 200)
                Color.objects.create(product=product, name='Brown', color_code='#795548')
            products.append(product)
        coupon = Coupon.objects.create(vendor=mine, code='DEMO10', discount=10)
        Coupon.objects.create(vendor=mine, code='DEMOOLD', discount=25, active=False)

        buyers = [person(name) for name in ('Achieng Njeri', 'David Mwangi', 'Fatuma Ali')]
        sellable = [p for p in products if p.status == 'published' and p.stock_qty]
        # buyer, days ago, product numbers in `sellable`, paid, fulfilled
        sales = [(buyers[0], 150, (0, 1), True, True), (buyers[1], 110, (2,), True, True),
                 (buyers[2], 75, (0, 3), True, True), (buyers[0], 45, (1, 2), True, False),
                 (admin, 40, (3, 5), True, True), (buyers[1], 12, (0, 2, 4), True, False),
                 (admin, 6, (4, 6), True, False), (buyers[2], 2, (1,), True, False),
                 (admin, 0, (5,), False, False)]
        for buyer, days, picked, paid, fulfilled in sales:
            self.order(buyer, timezone.now() - timedelta(days=days), [sellable[i] for i in picked], tax, paid,
                       fulfilled, coupon if days == 45 else None, admin, mine)

        for product, writer, rating, text, active in (
                (products[0], buyers[0], 5, 'Keeps tea warm.', True), (products[0], buyers[1], 4, 'Good size.', True),
                (products[1], buyers[2], 3, 'Smaller than I expected.', True),
                (products[2], buyers[1], 2, 'The stitching came loose.', False),
                (products[5], admin, 5, 'Great sound.', True)):
            Review.objects.create(product=product, user=writer, rating=rating, review=text, active=active)
        ProductFaq.objects.create(product=products[0], user=buyers[2], question='Is it dishwasher safe?')
        for product in (products[5], products[7]):
            Wishlist.objects.get_or_create(user=admin, product=product)
        self.stdout.write(self.style.SUCCESS(f'Demo data added around {admin.email}. Log out and in again to see "My shop".'))

    def order(self, buyer, when, products, tax, paid, fulfilled, coupon, admin, mine):
        order = CartOrder(buyer=buyer, full_name=buyer.full_name, email=buyer.email, mobile='0700000000',
                          address='Demo Road', city='Nairobi', state='Nairobi', country=tax.country,
                          payment_status='paid' if paid else 'pending',
                          order_status='fulfilled' if fulfilled else 'pending')
        order.save()
        lines = []
        for product in products:
            size = product.sizes.first()
            priced = Cart(product=product, qty=1 + len(lines) % 2, country=tax.country)  # never saved
            price_line(priced, size)
            off = (priced.subtotal * coupon.discount / 100).quantize(Decimal('0.01')) \
                if coupon and product.vendor == coupon.vendor else Decimal('0.00')
            line = CartOrderItem.objects.create(
                order=order, product=product, vendor=product.vendor, qty=priced.qty, price=priced.price,
                size=size.name if size else None, subtotal=priced.subtotal, shipping_amount=priced.shipping_amount,
                tax_fee=priced.tax_fee, service_fee=priced.service_fee, saved=off,
                delivery_status='delivered' if fulfilled else 'pending',
                initial_total=priced.total, total=priced.total - off)
            if off:
                line.coupon.add(coupon)
            lines.append(line)
        for name in ('subtotal', 'shipping_amount', 'tax_fee', 'service_fee', 'total', 'saved', 'initial_total'):
            setattr(order, name, sum(getattr(line, name) for line in lines))
        order.save()
        order.vendor.set({line.vendor for line in lines})
        if paid:  # made directly, so seeding sends no email
            if buyer == admin:
                Notification.objects.create(user=admin, order=order)
            for line in lines:
                if line.vendor == mine:
                    Notification.objects.create(vendor=mine, order=order, order_item=line)
        # `date` fills itself in on creation, so it is moved back afterwards
        CartOrder.objects.filter(pk=order.pk).update(date=when)
        CartOrderItem.objects.filter(order=order).update(date=when)
        Notification.objects.filter(order=order).update(date=when, seen=(timezone.now() - when).days > 30)
