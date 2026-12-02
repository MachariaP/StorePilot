from django.test import TestCase
from rest_framework_simplejwt.tokens import RefreshToken

from store.models import CartOrder, CartOrderItem, Product
from userauths.models import User

from .models import Vendor


class VendorTestCase(TestCase):
    """Two shops share one paid order; a third person has no shop."""

    def setUp(self):
        self.owner, self.rival, self.shopper = (
            User.objects.create_user(username=n, email=f'{n}@a.com') for n in ('owner', 'rival', 'shopper'))
        self.shop = Vendor.objects.create(user=self.owner, name='Mine')
        self.other = Vendor.objects.create(user=self.rival, name='Theirs')
        self.mug = Product.objects.create(title='Mug', vendor=self.shop, price=100, status='published')
        pen = Product.objects.create(title='Pen', vendor=self.other, price=50, status='published')
        self.order = CartOrder.objects.create(buyer=self.shopper, payment_status='paid', full_name='Ann', total=999)
        self.line = CartOrderItem.objects.create(order=self.order, product=self.mug, vendor=self.shop, qty=2,
                                                 subtotal=200, shipping_amount=20, saved=10, tax_fee=32)
        CartOrderItem.objects.create(order=self.order, product=pen, vendor=self.other, qty=1, subtotal=50)

    def auth(self, user=None):
        return {'HTTP_AUTHORIZATION': f'Bearer {RefreshToken.for_user(user or self.owner).access_token}'}

    def get(self, url, user=None):
        return self.client.get(f'/api/v1/{url}', **self.auth(user))

    def send(self, method, url, data=None, user=None):
        return getattr(self.client, method)(f'/api/v1/{url}', data or {}, content_type='application/json',
                                            **self.auth(user))


class StatsTests(VendorTestCase):
    def test_counts_only_my_shop(self):
        self.assertEqual(self.get('vendor/stats/').json(), {'products': 1, 'orders': 1, 'revenue': '210.00'})

    def test_needs_a_shop(self):
        self.assertEqual(self.get('vendor/stats/', self.shopper).status_code, 403)
        self.assertEqual(self.client.get('/api/v1/vendor/stats/').status_code, 401)


class ChartTests(VendorTestCase):
    def test_monthly_counts(self):
        data = self.get('vendor/charts/').json()
        month = self.line.date.strftime('%Y-%m')
        self.assertEqual(data, {'orders': [{'month': month, 'count': 1}], 'products': [{'month': month, 'count': 1}]})
