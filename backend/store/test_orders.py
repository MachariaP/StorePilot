from decimal import Decimal

from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework_simplejwt.tokens import RefreshToken

from userauths.models import User
from vendor.models import Vendor

from .models import Cart, CartOrder, Coupon, Product, Tax

CART = 'o' * 32
DETAILS = {'full_name': 'Ann', 'email': 'ann@a.com', 'mobile': '0700', 'address': '1 Road',
           'city': 'Nairobi', 'state': 'Nairobi', 'country': 'Kenya'}


@override_settings(SERVICE_FEE_PERCENT='10')
class CreateOrderTests(TestCase):
    def setUp(self):
        cache.clear()  # throttle counters
        self.vendor = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop', active=True)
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

    def coupon(self, order_id, code):
        return self.client.post('/api/v1/coupon/', {'order_id': order_id, 'coupon_code': code})

    def test_coupon_discounts_only_its_vendors_goods_and_only_once(self):
        other = Vendor.objects.create(user=User.objects.create_user(username='w', email='w@a.com'), name='Other', active=True)
        pen = Product.objects.create(title='Pen', vendor=other, price=50, stock_qty=5)
        self.client.post('/api/v1/cart/', {'cart_id': CART, 'product_id': pen.id, 'qty': 1})
        Coupon.objects.create(vendor=self.vendor, code='TEN', discount=10)
        Coupon.objects.create(vendor=self.vendor, code='HALF', discount=50)
        order_id = self.order().json()['order_id']
        before = CartOrder.objects.get().total
        self.assertEqual(self.coupon(order_id, 'TEN').json()['icon'], 'success')
        self.assertEqual(self.coupon(order_id, 'TEN').json()['icon'], 'warning')
        self.assertEqual(self.coupon(order_id, 'HALF').json()['icon'], 'warning')  # no stacking
        order = CartOrder.objects.get()
        self.assertEqual((order.saved, order.total, order.initial_total), (20, before - 20, before))
        mug, untouched = order.items.get(product=self.product), order.items.get(product=pen)
        self.assertEqual((mug.saved, mug.total, untouched.saved), (20, mug.initial_total - 20, 0))
        self.order()  # submitting again prices the order afresh
        self.assertEqual((CartOrder.objects.get().saved, CartOrder.objects.get().total), (0, before))

    def test_coupon_refusals(self):
        Coupon.objects.create(vendor=self.vendor, code='TEN', discount=10)
        Coupon.objects.create(vendor=self.vendor, code='OLD', discount=10, active=False)
        order_id = self.order().json()['order_id']
        for code in ('NOPE', 'OLD', ''):
            self.assertEqual(self.coupon(order_id, code).status_code, 400)
        self.assertEqual(self.coupon('guess', 'TEN').status_code, 404)
        CartOrder.objects.update(buyer=User.objects.create_user(username='m', email='m@a.com'))
        self.assertEqual(self.coupon(order_id, 'TEN').status_code, 404)  # somebody else's
        CartOrder.objects.update(buyer=None, payment_status='paid')
        self.assertEqual(self.coupon(order_id, 'TEN').status_code, 400)
        self.assertEqual(CartOrder.objects.get().saved, 0)
