"""An unpaid order is only payable while it could still be placed as it stands, and coupons have limits."""
from datetime import timedelta
from unittest.mock import patch

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.utils import timezone

from userauths.models import User
from vendor.models import Vendor

from .models import CartOrder, Coupon, FlashSale, Product

CART = 'p' * 32
DETAILS = {'full_name': 'Ann', 'email': 'ann@a.com', 'mobile': '0700', 'address': '1 Road',
           'city': 'Nairobi', 'state': 'Nairobi', 'country': 'Kenya'}


@override_settings(STRIPE_SECRET_KEY='sk_test_dummy')
class Base(TestCase):
    def setUp(self):
        cache.clear()
        self.shop = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop', active=True)
        self.mug = Product.objects.create(title='Mug', vendor=self.shop, price=1000, stock_qty=9, status='published')

    def order(self, cart=CART, **details):
        self.client.post('/api/v1/cart/', {'cart_id': cart, 'product_id': self.mug.pk, 'qty': 1})
        return self.client.post('/api/v1/orders/', {'cart_id': cart, **DETAILS, **details}).json()['order_id']

    def pay(self, oid):
        with patch('stripe.checkout.Session.create') as create, patch('stripe.checkout.Session.retrieve') as old:
            old.return_value.status = 'expired'
            create.return_value.id, create.return_value.url = 'cs_1', 'https://pay.test/1'
            return self.client.post(f'/api/v1/stripe-checkout/{oid}/')


class StaleOrderTests(Base):
    def test_a_change_since_the_order_stops_the_payment(self):
        now = timezone.now()
        sale = FlashSale.objects.create(title='s', percent=50, starts=now, ends=now + timedelta(hours=1))
        sale.products.add(self.mug)
        oid = self.order()
        self.assertEqual(self.pay(oid).status_code, 200)
        changes = [(FlashSale, {'active': False}, {'active': True}), (Vendor, {'active': False}, {'active': True}),
                   (Product, {'status': 'disabled'}, {'status': 'published'}), (Product, {'price': 2000}, {'price': 1000}),
                   (Product, {'shipping_amount': 99}, {'shipping_amount': 0}), (Product, {'stock_qty': 0}, {'stock_qty': 9})]
        for model, change, back in changes:
            model.objects.update(**change)
            self.assertEqual(self.pay(oid).status_code, 400, change)
            model.objects.update(**back)
        self.assertEqual(self.pay(oid).status_code, 200)


class CouponLimitTests(Base):
    def setUp(self):
        super().setUp()
        self.coupon = Coupon.objects.create(vendor=self.shop, code='TEN', discount=10)

    def apply(self, oid):
        return self.client.post('/api/v1/coupon/', {'order_id': oid, 'coupon_code': 'TEN'})

    def paid_with_coupon(self):
        oid = self.order()
        self.assertEqual(self.apply(oid).status_code, 200)
        CartOrder.objects.filter(oid=oid).update(payment_status='paid')

    def test_once_for_each_buyer(self):
        self.paid_with_coupon()
        again = self.apply(self.order(cart='q' * 32, email='ANN@a.com'))
        self.assertIn('already used', str(again.json()))
        self.assertEqual(self.apply(self.order(cart='r' * 32, email='ben@a.com')).status_code, 200)

    def test_the_use_limit(self):
        Coupon.objects.update(max_uses=1)
        self.paid_with_coupon()
        self.assertIn('used up', str(self.apply(self.order(cart='q' * 32, email='ben@a.com')).json()))

    def test_the_last_day_also_holds_for_an_order_already_discounted(self):
        Coupon.objects.update(expires=timezone.now().date() + timedelta(days=1))
        oid = self.order()
        self.assertEqual(self.apply(oid).status_code, 200)
        Coupon.objects.update(expires=timezone.now().date() - timedelta(days=2))
        self.assertIn('expired', str(self.pay(oid).json()))
        self.assertIn('expired', str(self.apply(self.order(cart='q' * 32)).json()))
