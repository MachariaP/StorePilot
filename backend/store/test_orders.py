from decimal import Decimal

from django.test import TestCase, override_settings
from rest_framework_simplejwt.tokens import RefreshToken

from userauths.models import User
from vendor.models import Vendor

from .models import Cart, CartOrder, Product, Tax

CART = 'o' * 32
DETAILS = {'full_name': 'Ann', 'email': 'ann@a.com', 'mobile': '0700', 'address': '1 Road',
           'city': 'Nairobi', 'state': 'Nairobi', 'country': 'Kenya'}


@override_settings(SERVICE_FEE_PERCENT='10')
class CreateOrderTests(TestCase):
    def setUp(self):
        self.vendor = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop')
        self.product = Product.objects.create(title='Mug', vendor=self.vendor, price=100, stock_qty=5)
        Tax.objects.create(country='Kenya', rate=16)
        self.client.post('/api/v1/cart/', {'cart_id': CART, 'product_id': self.product.id, 'qty': 2,
                                           'country': 'Atlantis'})

    def order(self, **data):
        return self.client.post('/api/v1/orders/', {'cart_id': CART, **DETAILS, **data})

    def test_prices_again_with_the_delivery_country(self):
        Product.objects.update(price=200)  # changed after it went into the cart
        response = self.order(total='1')
        self.assertEqual(response.status_code, 201)
        order = CartOrder.objects.get(oid=response.json()['order_id'])
        self.assertEqual((order.subtotal, order.tax_fee, order.service_fee, order.total),
                         (400, 64, 40, Decimal('504.00')))
        self.assertEqual((order.items.get().total, list(order.vendor.all())), (Decimal('504.00'), [self.vendor]))
        self.assertIsNone(order.buyer)
        self.assertEqual(len(order.oid), 22)

    def test_submitting_again_updates_the_same_draft(self):
        first = self.order().json()['order_id']
        second = self.order(city='Mombasa').json()['order_id']
        self.assertEqual(first, second)
        order = CartOrder.objects.get()
        self.assertEqual((order.city, order.items.count()), ('Mombasa', 1))
        CartOrder.objects.update(payment_status='paid')
        self.assertNotEqual(self.order().json()['order_id'], first)

    def test_refuses_what_cannot_be_sold(self):
        self.assertEqual(self.order(cart_id='z' * 32).status_code, 400)  # empty cart
        self.assertEqual(self.order(email='nonsense').status_code, 400)
        Product.objects.update(stock_qty=1)
        self.assertEqual(self.order().status_code, 400)
        Product.objects.update(stock_qty=5, status=Product.Status.DRAFT)
        self.assertEqual(self.order().status_code, 400)
        self.assertFalse(CartOrder.objects.exists())

    def test_cannot_order_another_accounts_cart(self):
        Cart.objects.update(user=User.objects.create_user(username='o', email='o@a.com'))
        self.assertEqual(self.order().status_code, 400)

    def test_checkout_shows_an_order_only_to_who_may_see_it(self):
        url = f"/api/v1/checkout/{self.order().json()['order_id']}/"
        data = self.client.get(url).json()
        self.assertEqual((data['full_name'], data['total'], data['items'][0]['product']['title']),
                         ('Ann', '252.00', 'Mug'))
        buyer = User.objects.create_user(username='m', email='m@a.com')
        CartOrder.objects.update(buyer=buyer)  # now it belongs to an account
        self.assertEqual(self.client.get(url).status_code, 404)
        auth = {'HTTP_AUTHORIZATION': f'Bearer {RefreshToken.for_user(buyer).access_token}'}
        self.assertEqual(self.client.get(url, **auth).status_code, 200)
        self.assertEqual(self.client.get('/api/v1/checkout/guess/').status_code, 404)
