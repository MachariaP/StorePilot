from django.test import TestCase

from userauths.models import User
from vendor.models import Vendor

from .models import Product


class SearchTests(TestCase):
    def test_finds_published_products_by_title(self):
        vendor = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop')
        Product.objects.create(title='Red Mug', vendor=vendor, status='published')
        Product.objects.create(title='Blue mug', vendor=vendor, status='draft')
        Product.objects.create(title='Pen', vendor=vendor, status='published')

        def titles(url):
            return [p['title'] for p in self.client.get(url).json()]

        self.assertEqual(titles('/api/v1/search/?query=MUG'), ['Red Mug'])
        for empty in ('/api/v1/search/', '/api/v1/search/?query=%20', '/api/v1/search/?query=zzz'):
            self.assertEqual(titles(empty), [])
