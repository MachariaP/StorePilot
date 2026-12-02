from datetime import timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken

from userauths.models import User
from vendor.models import Vendor

from .models import Cart, CartOrder, FlashSale, Product, Size

CART = 'f' * 32


class FlashSaleTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username='v', email='v@a.com')
        vendor = Vendor.objects.create(user=self.owner, name='Shop', active=True)
        self.mug = Product.objects.create(title='Mug', vendor=vendor, price=100, stock_qty=5, status='published')
        Size.objects.create(product=self.mug, name='L', price=200)
        now = timezone.now()
        self.sale = FlashSale.objects.create(percent=30, starts=now - timedelta(hours=1), ends=now + timedelta(hours=1))
        self.sale.products.add(self.mug)

    def shown(self):
        return self.client.get(f'/api/v1/products/{self.mug.slug}/').json()

    def test_prices_drop_while_it_runs_and_are_what_is_charged(self):
        data = self.shown()
        self.assertEqual((data['price'], data['old_price'], data['sale_percent']), ('70.00', '100.00', 30))
        sale = self.client.get('/api/v1/flash-sale/').json()
        self.assertEqual((sale['products'][0]['price'], 3500 < sale['seconds_left'] <= 3600), ('70.00', True))
        self.client.post('/api/v1/cart/', {'cart_id': CART, 'product_id': self.mug.id, 'qty': 1, 'size': 'L'})
        self.assertEqual(Cart.objects.get().price, 140)

    def test_prices_return_when_it_ends_even_for_what_is_already_in_a_cart(self):
        self.client.post('/api/v1/cart/', {'cart_id': CART, 'product_id': self.mug.id, 'qty': 1, 'size': 'L'})
        FlashSale.objects.update(ends=timezone.now() - timedelta(seconds=1))
        self.assertEqual((self.shown()['price'], self.shown()['sale_percent']), ('100.00', 0))
        self.assertEqual(self.client.get('/api/v1/flash-sale/').json()['products'], [])
        self.client.post('/api/v1/orders/', {'cart_id': CART, 'full_name': 'A', 'email': 'a@a.com', 'mobile': '1',
                                             'address': 'r', 'city': 'c', 'state': 's', 'country': 'Kenya'})
        self.assertEqual(CartOrder.objects.get().subtotal, 200)

    def test_future_or_switched_off_sales_do_nothing(self):
        for change in ({'starts': timezone.now() + timedelta(minutes=30)}, {'active': False}):
            FlashSale.objects.update(starts=timezone.now() - timedelta(hours=1), active=True)
            FlashSale.objects.update(**change)
            self.assertEqual(self.shown()['price'], '100.00')

    def test_the_shop_edits_its_own_price_not_the_sale_price(self):
        auth = {'HTTP_AUTHORIZATION': f'Bearer {RefreshToken.for_user(self.owner).access_token}'}
        mine = self.client.get(f'/api/v1/vendor/products/{self.mug.pid}/', **auth).json()
        self.assertEqual(mine['price'], '100.00')
