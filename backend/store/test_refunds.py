from types import SimpleNamespace
from unittest.mock import patch

from django.core import mail
from django.test import TestCase, override_settings
from rest_framework.exceptions import APIException

from userauths.models import User
from vendor.models import Vendor

from .models import CartOrder, CartOrderItem, Product, RefundRequest
from .payments import refund, reject_refund


@override_settings(STRIPE_SECRET_KEY='sk_test_dummy')
class RefundTests(TestCase):
    def setUp(self):
        vendor = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop', active=True)
        self.product = Product.objects.create(title='Mug', vendor=vendor, price=100, stock_qty=3)
        self.order = CartOrder.objects.create(payment_status='paid', payment_method='stripe', stripe_session_id='cs_1',
                                              email='ann@a.com', total=100)
        CartOrderItem.objects.create(order=self.order, product=self.product, vendor=vendor, qty=2)
        self.request = RefundRequest.objects.create(order=self.order, reason='Changed my mind')

    def state(self):
        self.order.refresh_from_db()
        self.product.refresh_from_db()
        return self.order.payment_status, self.order.order_status, self.product.stock_qty

    def test_a_card_refund_sends_once_restocks_and_tells_everyone(self):
        with patch('stripe.checkout.Session.retrieve', return_value=SimpleNamespace(payment_intent='pi_1')), \
                patch('stripe.Refund.create', return_value=SimpleNamespace(id='re_1')) as create, \
                self.captureOnCommitCallbacks(execute=True):
            refund(self.request, by_card=True)
            with self.assertRaises(APIException):
                refund(self.request, by_card=True)
        create.assert_called_once_with(api_key='sk_test_dummy', payment_intent='pi_1',
                                       idempotency_key=f'refund-{self.order.oid}')
        self.assertEqual(self.state(), ('refunded', 'cancelled', 5))
        self.assertEqual([m.to for m in mail.outbox], [['ann@a.com'], ['v@a.com']])

    def test_money_sent_by_hand_needs_a_reference_and_shipped_goods_stay_out(self):
        CartOrder.objects.update(payment_method='mpesa')
        for by_card in (True, False):
            with self.assertRaises(APIException):
                refund(self.request, by_card=by_card)
        self.assertEqual(self.state(), ('paid', 'pending', 3))
        CartOrderItem.objects.update(delivery_status='shipped')
        self.request.reference = 'QX1'
        self.request.save()
        refund(self.request, by_card=False)
        self.assertEqual(self.state(), ('refunded', 'cancelled', 3))

    def test_rejecting_needs_an_answer_and_changes_nothing(self):
        with self.assertRaises(APIException):
            reject_refund(self.request)
        self.request.response = 'Outside the return period.'
        self.request.save()
        with self.captureOnCommitCallbacks(execute=True):
            reject_refund(self.request)
        self.assertEqual(self.state(), ('paid', 'pending', 3))
        self.assertIn('Outside the return period', mail.outbox[0].body)

    def test_the_admin_page_opens(self):
        self.client.force_login(User.objects.create_superuser(username='a', email='a@a.com'))
        self.assertContains(self.client.get('/admin/store/refundrequest/'), 'Send the money back')
