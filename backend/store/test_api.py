from django.test import TestCase

from userauths.models import User
from vendor.models import Vendor

from .models import Category, Product


class CatalogApiTests(TestCase):
    def setUp(self):
        vendor = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop', active=True)
        shown = Category.objects.create(title='Shown')
        Category.objects.create(title='Hidden', active=False)
        self.product = Product.objects.create(title='Live', vendor=vendor, category=shown)
        self.draft = Product.objects.create(title='Secret', vendor=vendor, category=shown, status=Product.Status.DRAFT)
        self.vendor = vendor

    def test_lists_only_what_is_public(self):
        categories = self.client.get('/api/v1/category/').json()
        self.assertEqual([(c['title'], c['product_count']) for c in categories], [('Shown', 1)])  # drafts not counted
        products = self.client.get('/api/v1/products/').json()['results']
        self.assertEqual([p['title'] for p in products], ['Live'])

    def test_query_count_does_not_grow_with_products(self):
        for n in range(5):
            Product.objects.create(title=f'More {n}', vendor=self.vendor)
        with self.assertNumQueries(8):  # one of them counts the pages
            self.client.get('/api/v1/products/')

    def test_one_product_by_slug_and_drafts_stay_hidden(self):
        self.assertEqual(self.client.get('/api/v1/products/live/').json()['title'], 'Live')
        for slug in (self.draft.slug, 'missing'):
            self.assertEqual(self.client.get(f'/api/v1/products/{slug}/').status_code, 404)
