from types import SimpleNamespace
from unittest.mock import patch

import stripe
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework_simplejwt.tokens import RefreshToken

from userauths.models import User
from vendor.models import Vendor

from .models import Cart, CartOrder, Coupon, Notification, Product

CART = 'p' * 32
DETAILS = {'full_name': 'Ann', 'email': 'ann@a.com', 'mobile': '0700', 'address': '1 Road',
           'city': 'Nairobi', 'state': 'Nairobi', 'country': 'Kenya'}
SESSION = 'stripe.checkout.Session.'


def session(**values):
    return SimpleNamespace(**{'id': 'cs_1', 'url': 'https://pay.test/1', 'status': 'open', **values})


@override_settings(STRIPE_SECRET_KEY='sk_test_dummy', SERVICE_FEE_PERCENT='10', FRONTEND_URL='http://shop.test')
class StripeCheckoutTests(TestCase):
    def setUp(self):
        cache.clear()
        vendor = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop', active=True)
        product = Product.objects.create(title='Mug', vendor=vendor, price='100.50', stock_qty=5)
        Coupon.objects.create(vendor=vendor, code='TEN', discount=10)
        self.client.post('/api/v1/cart/', {'cart_id': CART, 'product_id': product.id, 'qty': 1})
        self.oid = self.order().json()['order_id']

    def order(self):
        return self.client.post('/api/v1/orders/', {'cart_id': CART, **DETAILS})

    def pay(self, oid=None):
        return self.client.post(f'/api/v1/stripe-checkout/{oid or self.oid}/', {'total': '1'})

    def test_charges_the_order_total_in_shillings(self):
        with patch(SESSION + 'create', return_value=session()) as create:
            self.assertEqual(self.pay().json(), {'url': 'https://pay.test/1'})
        sent = create.call_args.kwargs
        price = sent['line_items'][0]['price_data']
        self.assertEqual((price['currency'], price['unit_amount'], sent['client_reference_id']),
                         ('kes', 11055, self.oid))
        self.assertEqual(sent['success_url'],
                         f'http://shop.test/payment-success/{self.oid}?session_id={{CHECKOUT_SESSION_ID}}')
        self.assertEqual(CartOrder.objects.get().stripe_session_id, 'cs_1')

    def test_an_open_payment_page_is_closed_before_the_order_changes(self):
        for change in (self.pay, self.order,
                       lambda: self.client.post('/api/v1/coupon/', {'order_id': self.oid, 'coupon_code': 'TEN'})):
            CartOrder.objects.update(stripe_session_id='cs_old')
            with patch(SESSION + 'retrieve', return_value=session(id='cs_old')), \
                    patch(SESSION + 'expire') as expire, patch(SESSION + 'create', return_value=session()):
                self.assertLess(change().status_code, 300)
            expire.assert_called_once_with('cs_old', api_key='sk_test_dummy')

    def test_a_completed_payment_blocks_changes_and_leads_to_confirmation(self):
        CartOrder.objects.update(stripe_session_id='cs_done')
        with patch(SESSION + 'retrieve', return_value=session(id='cs_done', status='complete')):
            self.assertEqual(self.order().status_code, 400)
            self.assertIn('session_id=cs_done', self.pay().json()['url'])
        self.assertEqual(CartOrder.objects.get().stripe_session_id, 'cs_done')

    def test_refusals(self):
        self.assertEqual(self.pay('guess').status_code, 404)
        with patch(SESSION + 'create', side_effect=stripe.StripeError('secret detail')), \
                self.assertLogs('store.payments'):
            response = self.pay()
        self.assertEqual(response.status_code, 502)
        self.assertNotIn('secret detail', response.content.decode())
        with override_settings(STRIPE_SECRET_KEY=''):
            self.assertEqual(self.pay().status_code, 503)
        CartOrder.objects.update(payment_status='paid')
        self.assertEqual(self.pay().status_code, 400)

    def verify(self, session_id='cs_1', auth=None, **found):
        CartOrder.objects.update(stripe_session_id='cs_1')
        values = {'status': 'complete', 'payment_status': 'paid', 'client_reference_id': self.oid,
                  'amount_total': 11055, 'currency': 'kes', **found}
        with patch(SESSION + 'retrieve', return_value=session(**values)):
            return self.client.post('/api/v1/payment-success/', {'order_id': self.oid, 'session_id': session_id},
                                    **(auth or {}))

    def status(self):
        return CartOrder.objects.get().payment_status

    def test_marks_the_order_paid_once(self):
        self.assertEqual(self.verify().json()['status'], 'paid')
        self.assertEqual(self.status(), 'paid')
        self.assertEqual(self.verify().json()['status'], 'already_paid')

    def test_does_not_believe_a_payment_that_is_not_this_orders(self):
        self.assertEqual(self.verify(session_id='cs_other').status_code, 400)
        for wrong in ({'amount_total': 100}, {'currency': 'usd'}, {'client_reference_id': 'someone-else'}):
            with self.assertLogs('store.payments'):
                self.assertEqual(self.verify(**wrong).status_code, 400)
        self.assertEqual(self.verify(status='open', payment_status='unpaid').json()['status'], 'unpaid')
        self.assertEqual(self.verify(status='expired', payment_status='unpaid').json()['status'], 'cancelled')
        CartOrder.objects.update(buyer=User.objects.create_user(username='m', email='m@a.com'))
        self.assertEqual(self.verify().status_code, 404)
        self.assertEqual(self.status(), 'pending')

    def test_notifies_buyer_and_vendor_once(self):
        buyer = User.objects.create_user(username='b', email='b@a.com')
        CartOrder.objects.update(buyer=buyer)
        auth = {'HTTP_AUTHORIZATION': f'Bearer {RefreshToken.for_user(buyer).access_token}'}
        self.verify(auth=auth)
        self.verify(auth=auth)
        order = CartOrder.objects.get()
        self.assertEqual(Notification.objects.filter(order=order).count(), 2)
        self.assertEqual(Notification.objects.get(user=buyer).vendor, None)
        self.assertEqual(Notification.objects.get(vendor__name='Shop').order_item, order.items.get())

    def test_a_guest_order_notifies_only_vendors_and_failures_notify_nobody(self):
        self.verify(status='open', payment_status='unpaid')
        self.assertFalse(Notification.objects.exists())
        self.verify()
        self.assertEqual([n.user for n in Notification.objects.all()], [None])

    def test_emails_buyer_and_each_vendor_once_after_payment(self):
        CartOrder.objects.update(full_name='<b>Ann</b>')
        with self.captureOnCommitCallbacks(execute=True):
            self.verify()
            self.verify()
        buyer, vendor = mail.outbox
        self.assertEqual((buyer.to, vendor.to), (['ann@a.com'], ['v@a.com']))
        self.assertIn('Total paid: KSh 110.55', buyer.body)
        self.assertIn('&lt;b&gt;Ann', buyer.alternatives[0][0])
        self.assertIn('Mug x 1', vendor.body)
        self.assertNotIn('110.55', vendor.body)  # the buyer's total is not the vendor's business

    def test_a_mail_failure_does_not_undo_the_payment(self):
        with patch('store.emails.send_mail', side_effect=OSError('no server')) as send, \
                self.assertLogs('django', level='ERROR'), self.captureOnCommitCallbacks(execute=True):
            self.assertEqual(self.verify().json()['status'], 'paid')
        self.assertEqual((send.call_count, self.status()), (2, 'paid'))

    def test_a_payment_takes_stock_and_empties_the_cart_once(self):
        self.verify()
        self.verify()
        product = Product.objects.get()
        self.assertEqual((product.stock_qty, product.in_stock, Cart.objects.count()), (4, True, 0))

    def test_no_payment_starts_for_sold_out_goods(self):
        Product.objects.update(stock_qty=0)
        response = self.pay()
        self.assertEqual(response.status_code, 400)
        self.assertIn('left', response.content.decode())
