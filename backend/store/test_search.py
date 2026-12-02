from django.test import TestCase

from userauths.models import User
from vendor.models import Vendor

from .models import Category, Product


class SearchTests(TestCase):
    def test_finds_published_products_by_title(self):
        vendor = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop', active=True)
        Product.objects.create(title='Red Mug', vendor=vendor, status='published')
        Product.objects.create(title='Blue mug', vendor=vendor, status='draft')
        Product.objects.create(title='Pen', vendor=vendor, status='published')

        def titles(url):
            return [p['title'] for p in self.client.get(url).json()]

        self.assertEqual(titles('/api/v1/search/?query=MUG'), ['Red Mug'])
        for empty in ('/api/v1/search/', '/api/v1/search/?query=%20', '/api/v1/search/?query=zzz'):
            self.assertEqual(titles(empty), [])


class BrowseTests(TestCase):
    def setUp(self):
        vendor = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop', active=True)
        home = Category.objects.create(title='Kitchen')
        for n in range(14):
            Product.objects.create(title=f'Item {n:02}', vendor=vendor, price=n * 10, stock_qty=n % 2,
                                   category=home if n < 3 else None, status='published')

    def get(self, query):
        return self.client.get(f'/api/v1/products/{query}')

    def test_filters_sorts_and_pages(self):
        self.assertEqual(len(self.get('').json()), 14)
        page = self.get('?page=1&sort=price').json()
        self.assertEqual((page['count'], len(page['results']), page['results'][0]['title']), (14, 12, 'Item 00'))
        self.assertEqual(len(self.get('?page=2').json()['results']), 2)
        self.assertEqual(len(self.get('?category=kitchen').json()), 3)
        self.assertEqual({p['title'] for p in self.get('?min_price=10&max_price=30&in_stock=true').json()}, {'Item 01', 'Item 03'})
        for bad in ('?sort=secret', '?min_price=abc', '?page=99'):
            self.assertGreaterEqual(self.get(bad).status_code, 400)
        self.assertEqual(len(self.client.get('/api/v1/search/?query=kitch').json()), 3)


class UnapprovedShopTests(TestCase):
    def test_nothing_from_an_unapproved_shop_is_shown_or_sold(self):
        vendor = Vendor.objects.create(user=User.objects.create_user(username='u', email='u@a.com'), name='New')
        mug = Product.objects.create(title='Mug', vendor=vendor, price=5, status='published')
        self.assertEqual(self.client.get('/api/v1/products/').json(), [])
        self.assertEqual(self.client.get(f'/api/v1/products/{mug.slug}/').status_code, 404)
        self.assertEqual(self.client.post('/api/v1/cart/', {'cart_id': 'c' * 32, 'product_id': mug.id, 'qty': 1}).status_code, 400)
