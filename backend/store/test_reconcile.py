import hashlib
import hmac
import json
import time
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase, override_settings

from .models import CartOrder
from .test_mpesa import MpesaFixture

SECRET = 'whsec_test_only'


@override_settings(STRIPE_SECRET_KEY='sk_test_dummy', STRIPE_WEBHOOK_SECRET=SECRET)
class StripeWebhookTests(TestCase):
    def send(self, secret=SECRET, session='cs_1'):
        order = CartOrder.objects.create(stripe_session_id='cs_1')
        body = json.dumps({'id': 'evt_1', 'object': 'event', 'type': 'checkout.session.completed',
                           'data': {'object': {'id': session, 'object': 'checkout.session',
                                               'client_reference_id': order.oid}}})
        stamp = int(time.time())
        signature = hmac.new(secret.encode(), f'{stamp}.{body}'.encode(), hashlib.sha256).hexdigest()
        with patch('store.views.verify_payment') as verify:
            response = self.client.post('/api/v1/stripe-webhook/', body, content_type='application/json',
                                        HTTP_STRIPE_SIGNATURE=f't={stamp},v1={signature}')
        return response.status_code, verify.call_count

    def test_only_a_signed_report_about_the_orders_own_session_is_checked(self):
        self.assertEqual(self.send(), (200, 1))
        CartOrder.objects.all().delete()
        self.assertEqual(self.send(session='cs_other'), (200, 0))
        CartOrder.objects.all().delete()
        self.assertEqual(self.send(secret='whsec_forged'), (400, 0))


@override_settings(MPESA_CONSUMER_KEY='k', MPESA_CONSUMER_SECRET='s', MPESA_SHORTCODE='174379',
                   MPESA_PASSKEY='p', MPESA_CALLBACK_URL='https://shop.test/cb', SERVICE_FEE_PERCENT='10')
class MpesaCallbackTests(MpesaFixture):
    def callback(self, request_id='ws_1', result=0):
        body = {'Body': {'stkCallback': {'CheckoutRequestID': request_id, 'ResultCode': result}}}
        return self.client.post('/api/v1/payment-callback/', body, content_type='application/json')

    def test_a_callback_only_prompts_a_check(self):
        self.call(self.pay, self.sent())
        response, post = self.call(self.callback, self.answer('4999'))  # claims success; Safaricom says not yet
        self.assertEqual((response.status_code, CartOrder.objects.get().payment_status), (200, 'pending'))
        self.call(self.callback, self.answer('0'))
        self.assertEqual(CartOrder.objects.get().payment_status, 'paid')
        self.assertEqual(self.callback('unknown').status_code, 200)
        self.assertEqual(self.client.post('/api/v1/payment-callback/', {}).status_code, 400)

    def test_the_scheduled_check_records_a_payment_nobody_returned_for(self):
        self.call(self.pay, self.sent())
        out = StringIO()
        self.call(lambda: call_command('reconcile_payments', stdout=out), self.answer('0'))
        self.assertIn('1 order(s) newly paid', out.getvalue())
        self.assertEqual(CartOrder.objects.get().payment_status, 'paid')
