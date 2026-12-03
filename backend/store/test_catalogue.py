import tempfile
from io import StringIO

from django.core.management import CommandError, call_command
from django.db.models import Count
from django.test import TestCase, override_settings

from userauths.models import User
from vendor.models import Vendor

from .models import CartOrder, CartOrderItem, Category, Product


@override_settings(DEBUG=True, MEDIA_ROOT=tempfile.mkdtemp())
class CatalogueTests(TestCase):
    def run_command(self, **options):
        call_command('seed_catalogue', stdout=StringIO(), **options)

    def setUp(self):
        admin = User.objects.create_superuser(username='boss', email='boss@a.com')
        Vendor.objects.create(user=admin, name='Mine', active=True)

    def test_adds_ten_per_category_spread_evenly_with_linked_pictures_and_removes_them(self):
        self.run_command()
        self.run_command()
        self.assertEqual(Product.objects.count(), 130)
        menu = self.client.get('/api/v1/category/').json()
        self.assertEqual({top['product_count'] for top in menu}, {10})
        furniture = next(top for top in menu if top['title'] == 'Furniture')
        security = next(group for group in furniture['children'] if group['title'] == 'Security')
        self.assertEqual([(link['title'], link['product_count']) for link in security['children']], [('Safes', 4)])
        self.assertEqual(self.client.get(f"/api/v1/products/?category={furniture['slug']}").json()['count'], 10)
        self.assertEqual(self.client.get(f"/api/v1/products/?category={security['slug']}").json()['count'], 4)
        self.assertFalse(Product.objects.filter(category__parent=None).exists())
        spread = [row['n'] for row in Vendor.objects.annotate(n=Count('product')).values('n') if row['n']]
        self.assertLessEqual(max(spread) - min(spread), 1)
        shown = self.client.get('/api/v1/products/?page=1&sort=featured').json()['results'][0]
        self.assertTrue(shown['image'].startswith('https://cdn.stocksnap.io/'), shown['image'])
        self.assertTrue(shown['category']['image'].startswith('https://'))

        sold = Product.objects.first()
        order = CartOrder.objects.create()
        CartOrderItem.objects.create(order=order, product=sold, vendor=sold.vendor, qty=1)
        self.run_command(remove=True)
        self.assertEqual(list(Product.objects.values_list('status', flat=True)), ['disabled'])
        self.assertEqual(Category.objects.count(), 1)

    def test_adds_only_missing_categories_and_draws_the_safes(self):
        self.run_command()
        Product.objects.filter(category__title='Furniture').delete()
        self.run_command()
        self.assertEqual(Product.objects.count(), 130)
        safes = Product.objects.filter(title__startswith='Diplomat')
        self.assertEqual(safes.count(), 4)
        self.assertEqual(sorted(int(p.price) for p in safes), [11500, 18500, 32000, 54000])
        shown = self.client.get(f'/api/v1/products/{safes.first().slug}/').json()
        self.assertTrue(shown['image'].endswith('.png') and 'demo-safe' in shown['image'], shown['image'])

    def test_refused_outside_development(self):
        with override_settings(DEBUG=False), self.assertRaises(CommandError):
            self.run_command()
