from decimal import Decimal

from django.test import TestCase, override_settings
from rest_framework_simplejwt.tokens import RefreshToken

from userauths.models import User
from vendor.models import Vendor

from .models import Cart, Product, Size, Tax

CART = 'c' * 32


class CartApiTests(TestCase):
    def setUp(self):
        vendor = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop', active=True)
        self.product = Product.objects.create(title='Mug', vendor=vendor, price=100, shipping_amount=10, stock_qty=5)
        Size.objects.create(product=self.product, name='Big', price=150)
        Size.objects.create(product=self.product, name='Standard')  # no price of its own
        self.buyer = User.objects.create_user(username='b', email='b@a.com')

    def add(self, user=None, **data):
        headers = {'HTTP_AUTHORIZATION': f'Bearer {RefreshToken.for_user(user).access_token}'} if user else {}
        payload = {'cart_id': CART, 'product_id': self.product.id, 'qty': 2, 'size': 'Standard', **data}
        return self.client.post('/api/v1/cart/', payload, **headers)

    def test_prices_come_from_the_server_and_lines_update(self):
        self.assertEqual(self.add(price='0.01', shipping_amount='0', user_id=self.buyer.id).status_code, 201)
        line = Cart.objects.get()
        self.assertEqual((line.price, line.subtotal, line.shipping_amount), (100, 200, 20))
        self.assertIsNone(line.user)  # a browser cannot claim an account
        self.assertEqual(self.add(qty=3, size='Big').status_code, 200)
        line = Cart.objects.get()
        self.assertEqual((line.price, line.subtotal), (150, 450))

    def test_rejects_impossible_choices(self):
        for bad in ({'qty': 0}, {'qty': 6}, {'size': 'Huge'}, {'size': ''}, {'color': 'Pink'}, {'cart_id': 'short'}):
            self.assertEqual(self.add(**bad).status_code, 400, bad)
        Product.objects.update(status=Product.Status.DRAFT)
        self.assertEqual(self.add().status_code, 400)

    def test_carts_are_private(self):
        self.assertEqual(self.add(user=self.buyer).status_code, 201)
        self.assertEqual(self.add().status_code, 403)
        self.assertEqual(self.client.get('/api/v1/cart/').json(), [])
        self.assertEqual(self.client.get(f'/api/v1/cart/?cart_id={CART}').json(), [])
        token = RefreshToken.for_user(self.buyer).access_token
        mine = self.client.get(f'/api/v1/cart/?cart_id={CART}', HTTP_AUTHORIZATION=f'Bearer {token}').json()
        self.assertEqual(Decimal(mine[0]['subtotal']), 200)

    @override_settings(SERVICE_FEE_PERCENT='10')
    def test_tax_and_service_fee_are_percentages_of_the_subtotal(self):
        Tax.objects.create(country='Kenya', rate=16)
        self.add(country='kenya')
        line = Cart.objects.get()
        self.assertEqual((line.tax_fee, line.service_fee, line.total), (32, 20, Decimal('272.00')))
        self.add(country='Atlantis')  # no rate recorded
        self.assertEqual(Cart.objects.get().tax_fee, 0)

    @override_settings(SERVICE_FEE_PERCENT='10')
    def test_totals_add_up_only_your_cart(self):
        other = Product.objects.create(title='Cup', vendor=self.product.vendor, price='0.10', stock_qty=9)
        self.add()
        self.add(product_id=other.id, qty=3, size='')
        totals = self.client.get(f'/api/v1/cart/totals/?cart_id={CART}').json()
        self.assertEqual(totals, {'subtotal': '200.30', 'shipping_amount': '20.00', 'tax_fee': '0.00',
                                  'service_fee': '20.03', 'total': '240.33'})
        self.assertEqual(self.client.get('/api/v1/cart/totals/?cart_id=other').json()['total'], '0.00')

    def test_only_the_cart_holder_can_remove_a_line(self):
        self.add(user=self.buyer)
        url = f'/api/v1/cart/{Cart.objects.get().id}/'
        token = RefreshToken.for_user(self.buyer).access_token
        auth = {'HTTP_AUTHORIZATION': f'Bearer {token}'}
        self.assertEqual(self.client.delete(f'{url}?cart_id={CART}').status_code, 404)  # not logged in
        self.assertEqual(self.client.delete(url, **auth).status_code, 404)  # no cart ID
        self.assertEqual(self.client.delete(f'{url}?cart_id={CART}', **auth).status_code, 204)
        self.assertFalse(Cart.objects.exists())
