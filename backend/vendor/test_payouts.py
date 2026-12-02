from django.core import mail
from rest_framework.exceptions import APIException

from store.models import CartOrder, CartOrderItem
from userauths.models import User

from .payouts import create_payout, mark_sent
from .tests import VendorTestCase


class PayoutRuleTests(VendorTestCase):
    def test_pays_delivered_sales_once_and_takes_refunds_back(self):
        with self.assertRaises(APIException):
            create_payout(self.shop)  # not delivered yet
        CartOrderItem.objects.update(delivery_status='delivered')
        first = create_payout(self.shop)
        self.assertEqual(first.amount, 210)  # 200 goods + 20 shipping - 10 coupon, only this shop
        with self.assertRaises(APIException):
            create_payout(self.shop)
        with self.assertRaises(APIException):
            mark_sent(first)  # no reference
        first.reference = 'QX9'
        first.save()
        with self.captureOnCommitCallbacks(execute=True):
            mark_sent(first)
        self.assertEqual(mail.outbox[0].to, ['owner@a.com'])

        CartOrder.objects.update(payment_status='refunded')  # after the shop was paid
        later = CartOrder.objects.create(payment_status='paid')
        CartOrderItem.objects.create(order=later, product=self.mug, vendor=self.shop, qty=3, subtotal=300,
                                     delivery_status='delivered')
        self.assertEqual(create_payout(self.shop).amount, 90)  # 300 less the 210 to take back
        with self.assertRaises(APIException):
            create_payout(self.shop)

    def test_the_admin_pages_open(self):
        self.client.force_login(User.objects.create_superuser(username='a', email='a@a.com'))
        self.assertContains(self.client.get('/admin/vendor/vendor/'), 'Ready to pay')
        self.assertEqual(self.client.get('/admin/vendor/payout/').status_code, 200)


class PayoutListTests(VendorTestCase):
    def test_i_see_only_my_money(self):
        self.assertEqual(self.get('vendor/payouts/').json()['waiting'], '210.00')
        CartOrderItem.objects.update(delivery_status='delivered')
        create_payout(self.shop)
        data = self.get('vendor/payouts/').json()
        self.assertEqual((data['ready'], [p['amount'] for p in data['history']]), ('0.00', ['210.00']))
        self.assertEqual(self.get('vendor/payouts/', self.rival).json()['history'], [])
        self.assertEqual(self.get('vendor/payouts/', self.shopper).status_code, 403)
