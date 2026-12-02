from types import SimpleNamespace
from unittest.mock import patch

from django.core.cache import cache
from django.test import TestCase, override_settings

from userauths.models import User
from vendor.models import Vendor

from .models import CartOrder, Notification, Product

CART = 'm' * 32
DETAILS = {'full_name': 'Ann', 'email': 'ann@a.com', 'mobile': '0712345678', 'address': '1 Road',
           'city': 'Nairobi', 'state': 'Nairobi', 'country': 'Kenya'}
SENT = {'ResponseCode': '0', 'CheckoutRequestID': 'ws_1'}


def reply(data, ok=True):
    return SimpleNamespace(ok=ok, json=lambda: data, raise_for_status=lambda: None)


@override_settings(MPESA_CONSUMER_KEY='k', MPESA_CONSUMER_SECRET='s', MPESA_SHORTCODE='174379',
                   MPESA_PASSKEY='p', MPESA_CALLBACK_URL='https://shop.test/cb', SERVICE_FEE_PERCENT='10')
class MpesaFixture(TestCase):
    def sent(self):
        return reply(SENT)

    def answer(self, code):
        return reply({'ResultCode': code})

    def setUp(self):
        cache.clear()
        vendor = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop', active=True)
        product = Product.objects.create(title='Mug', vendor=vendor, price='100.50', stock_qty=5)
        self.client.post('/api/v1/cart/', {'cart_id': CART, 'product_id': product.id, 'qty': 1})
        self.oid = self.order().json()['order_id']

    def order(self):
        return self.client.post('/api/v1/orders/', {'cart_id': CART, **DETAILS})

    def call(self, action, *replies):
        """Run a request while Safaricom answers with `replies`, one per call after the token."""
        with patch('requests.get', return_value=reply({'access_token': 't'})), \
                patch('requests.post', side_effect=list(replies)) as post:
            return action(), post

    def pay(self, phone='0712345678'):
        return self.client.post(f'/api/v1/mpesa/{self.oid}/', {'phone': phone})

    def check(self):
        return self.client.post(f'/api/v1/mpesa/{self.oid}/status/')


@override_settings(MPESA_CONSUMER_KEY='k', MPESA_CONSUMER_SECRET='s', MPESA_SHORTCODE='174379',
                   MPESA_PASSKEY='p', MPESA_CALLBACK_URL='https://shop.test/cb', SERVICE_FEE_PERCENT='10')
class MpesaTests(MpesaFixture):
    def test_prompts_for_whole_shillings_and_marks_paid_once(self):
        response, post = self.call(self.pay, reply(SENT))
        self.assertEqual(response.json(), {'status': 'sent'})
        sent = post.call_args.kwargs['json']
        self.assertEqual((sent['Amount'], sent['PhoneNumber']), (111, '254712345678'))  # total 110.55
        self.assertEqual(self.call(self.check, reply({'ResultCode': '0'}))[0].json(), {'status': 'paid'})
        self.assertEqual(self.check().json(), {'status': 'paid'})
        self.assertEqual((CartOrder.objects.get().payment_status, Notification.objects.count()), ('paid', 1))

    def test_only_a_clear_answer_decides(self):
        self.call(self.pay, reply(SENT))
        busy = reply({'errorMessage': 'The transaction is being processed'}, ok=False)
        for answer, status in ((busy, 'pending'), (reply({'ResultCode': '4999'}), 'pending'),
                               (reply({'ResultCode': '1032'}), 'failed')):
            self.assertEqual(self.call(self.check, answer)[0].json(), {'status': status})
        self.assertEqual(CartOrder.objects.get().payment_status, 'pending')

    def test_nothing_changes_while_a_prompt_could_still_pay(self):
        self.call(self.pay, reply(SENT))
        for action in (self.pay, self.order):
            waiting = [reply({'ResultCode': '4999'})] * 2
            self.assertEqual(self.call(action, *waiting)[0].status_code, 400)
        self.assertEqual(self.call(self.order, reply({'ResultCode': '1032'}))[0].status_code, 201)
        self.assertEqual(CartOrder.objects.get().mpesa_request_id, '')

    def test_pressing_pay_again_confirms_an_earlier_payment(self):
        self.call(self.pay, reply(SENT))
        response, post = self.call(self.pay, reply({'ResultCode': '0'}))
        self.assertEqual((response.json(), post.call_count), ({'status': 'paid'}, 1))  # no second prompt

    def test_refusals(self):
        self.assertEqual(self.pay('12345').status_code, 400)
        self.assertEqual(self.check().status_code, 400)  # nothing started
        with self.assertLogs('store.mpesa'):
            response = self.call(self.pay, reply({'errorMessage': 'secret detail'}, ok=False))[0]
        self.assertEqual(response.status_code, 502)
        self.assertNotIn('secret', response.content.decode())
        with override_settings(MPESA_PASSKEY=''):
            self.assertEqual(self.pay().status_code, 503)
        CartOrder.objects.update(buyer=User.objects.create_user(username='m', email='m@a.com'))
        self.assertEqual(self.pay().status_code, 404)
