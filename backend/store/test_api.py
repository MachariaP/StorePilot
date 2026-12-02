from django.test import TestCase

from userauths.models import User
from vendor.models import Vendor

from .models import Category, Product


class CatalogApiTests(TestCase):
    def setUp(self):
        vendor = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop')
        Category.objects.create(title='Shown')
        Category.objects.create(title='Hidden', active=False)
        self.product = Product.objects.create(title='Live', vendor=vendor)
        self.draft = Product.objects.create(title='Secret', vendor=vendor, status=Product.Status.DRAFT)
        self.vendor = vendor

    def test_lists_only_what_is_public(self):
        categories = self.client.get('/api/v1/category/').json()
        self.assertEqual([c['title'] for c in categories], ['Shown'])
        products = self.client.get('/api/v1/products/').json()
        self.assertEqual([p['title'] for p in products], ['Live'])

    def test_query_count_does_not_grow_with_products(self):
        for n in range(5):
            Product.objects.create(title=f'More {n}', vendor=self.vendor)
        with self.assertNumQueries(6):
            self.client.get('/api/v1/products/')
