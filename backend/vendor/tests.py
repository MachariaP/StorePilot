import json
import re
import tempfile
from datetime import timedelta
from io import BytesIO
from unittest.mock import patch

from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.test.client import BOUNDARY, MULTIPART_CONTENT, encode_multipart
from django.utils import timezone
from PIL import Image
from rest_framework_simplejwt.tokens import RefreshToken

from store.models import CartOrder, CartOrderItem, Coupon, Notification, Product, Review
from userauths.models import User

from .models import PhoneCode, Vendor
from .sms import SmsError, send_sms


class VendorTestCase(TestCase):
    """Two shops share one paid order; a third person has no shop."""

    def setUp(self):
        self.owner, self.rival, self.shopper = (
            User.objects.create_user(username=n, email=f'{n}@a.com') for n in ('owner', 'rival', 'shopper'))
        self.shop = Vendor.objects.create(user=self.owner, name='Mine')
        self.other = Vendor.objects.create(user=self.rival, name='Theirs')
        self.mug = Product.objects.create(title='Mug', vendor=self.shop, price=100, status='published')
        pen = Product.objects.create(title='Pen', vendor=self.other, price=50, status='published')
        self.order = CartOrder.objects.create(buyer=self.shopper, payment_status='paid', full_name='Ann', total=999)
        self.line = CartOrderItem.objects.create(order=self.order, product=self.mug, vendor=self.shop, qty=2,
                                                 subtotal=200, shipping_amount=20, saved=10, tax_fee=32)
        CartOrderItem.objects.create(order=self.order, product=pen, vendor=self.other, qty=1, subtotal=50)

    def auth(self, user=None):
        return {'HTTP_AUTHORIZATION': f'Bearer {RefreshToken.for_user(user or self.owner).access_token}'}

    def get(self, url, user=None):
        return self.client.get(f'/api/v1/{url}', **self.auth(user))

    def send(self, method, url, data=None, user=None):
        return getattr(self.client, method)(f'/api/v1/{url}', data or {}, content_type='application/json',
                                            **self.auth(user))


class StatsTests(VendorTestCase):
    def test_counts_only_my_shop(self):
        self.assertEqual(self.get('vendor/stats/').json(), {'products': 1, 'orders': 1, 'revenue': '210.00'})

    def test_needs_a_shop(self):
        self.assertEqual(self.get('vendor/stats/', self.shopper).status_code, 403)
        self.assertEqual(self.client.get('/api/v1/vendor/stats/').status_code, 401)


class ChartTests(VendorTestCase):
    def test_monthly_counts(self):
        data = self.get('vendor/charts/').json()
        month = self.line.date.strftime('%Y-%m')
        self.assertEqual(data, {'orders': [{'month': month, 'count': 1}], 'products': [{'month': month, 'count': 1}]})


class ProductAndOrderTests(VendorTestCase):
    def test_i_see_only_my_products_and_my_part_of_an_order(self):
        Product.objects.create(title='Draft', vendor=self.shop, status='draft')
        self.assertEqual({p['title'] for p in self.get('vendor/products/').json()}, {'Draft', 'Mug'})
        order = self.get(f'vendor/orders/{self.order.oid}/').json()
        self.assertEqual([i['title'] for i in order['items']], ['Mug'])
        self.assertEqual((order['earned'], 'total' in order), ('210.00', False))
        self.assertEqual(len(self.get('vendor/orders/').json()), 1)
        self.assertEqual(self.get('vendor/revenue/').json(), {'revenue': '210.00'})

    def test_unpaid_and_unrelated_orders_are_hidden(self):
        CartOrder.objects.update(payment_status='pending')
        self.assertEqual(self.get(f'vendor/orders/{self.order.oid}/').status_code, 404)
        self.assertEqual(self.get('vendor/orders/').json(), [])


class EarningAndReviewTests(VendorTestCase):
    def test_product_filter_and_earnings(self):
        self.assertEqual(self.get('vendor/products/?status=draft').json(), [])
        data = self.get('vendor/earnings/').json()
        self.assertEqual((data['total'], data['last_30_days'], data['months'][0]['sales']), ('210.00', '210.00', 2))

    def test_a_shop_can_only_reply_to_reviews_of_its_products(self):
        review = Review.objects.create(user=self.shopper, product=self.mug, review='Ok', rating=2)
        url = f'vendor/reviews/{review.id}/'
        self.assertEqual(self.send('patch', url, {'reply': 'Sorry', 'rating': 5, 'active': True}).status_code, 200)
        review.refresh_from_db()
        self.assertEqual((review.reply, review.rating, review.active), ('Sorry', 2, False))
        self.assertEqual(self.send('patch', url, {'reply': 'x'}, self.rival).status_code, 404)
        self.assertEqual(self.send('delete', url).status_code, 405)
        self.assertEqual(self.get('vendor/reviews/', self.rival).json(), [])


class CouponTests(VendorTestCase):
    def test_i_manage_only_my_coupons(self):
        made = self.send('post', 'vendor/coupons/', {'code': 'TEN', 'discount': 10, 'vendor': self.other.id})
        self.assertEqual(made.status_code, 201)
        coupon = Coupon.objects.get()
        self.assertEqual(coupon.vendor, self.shop)
        url = f'vendor/coupons/{coupon.id}/'
        for bad in ({'code': 'TEN', 'discount': 5}, {'code': 'A', 'discount': 0}, {'code': 'B', 'discount': 101}):
            self.assertEqual(self.send('post', 'vendor/coupons/', bad).status_code, 400)
        self.assertEqual(self.send('patch', url, {'code': 'TEN', 'active': False}).status_code, 200)
        self.assertEqual(self.send('delete', url, user=self.rival).status_code, 404)
        self.assertEqual(self.send('delete', url).status_code, 204)


class NotificationTests(VendorTestCase):
    def test_summary_and_marking_as_read(self):
        note = Notification.objects.create(vendor=self.shop, order=self.order, order_item=self.line)
        Notification.objects.create(vendor=self.other)
        data = self.get('vendor/notifications/').json()
        self.assertEqual((data['total'], data['unread'], data['notifications'][0]['item']), (1, 1, 'Mug'))
        url = f'vendor/notifications/{note.id}/seen/'
        self.assertEqual(self.send('post', url, user=self.rival).status_code, 404)
        self.assertEqual(self.send('post', url).status_code, 200)
        self.assertEqual(self.get('vendor/notifications/').json()['read'], 1)


class ShopTests(VendorTestCase):
    def test_i_edit_my_shop_but_not_its_approval(self):
        response = self.send('patch', 'vendor/shop/', {'name': 'New', 'active': True, 'slug': 'hijack'})
        self.assertEqual(response.status_code, 200)
        self.shop.refresh_from_db()
        self.assertEqual((self.shop.name, self.shop.active, self.shop.slug), ('New', False, 'mine'))

    def test_the_public_page_shows_published_products_only(self):
        self.assertEqual(self.client.get('/api/v1/shop/mine/').status_code, 404)  # not approved yet
        Vendor.objects.update(active=True)
        Product.objects.create(title='Draft', vendor=self.shop, status='draft')
        self.assertEqual(self.client.get('/api/v1/shop/mine/').json()['name'], 'Mine')
        self.assertEqual([p['title'] for p in self.client.get('/api/v1/shop/mine/products/').json()['results']], ['Mug'])
        self.assertEqual(self.client.get('/api/v1/shop/none/products/').status_code, 404)


def picture(name='a.png'):
    data = BytesIO()
    Image.new('RGB', (4, 4)).save(data, 'PNG')
    return SimpleUploadedFile(name, data.getvalue())


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ProductWriteTests(VendorTestCase):
    def form(self, method, url, details=None, user=None, **data):
        if details is not None:
            data['details'] = json.dumps(details)
        if method == 'post':  # the test client builds the form itself
            return self.client.post(f'/api/v1/{url}', data, **self.auth(user))
        return self.client.patch(f'/api/v1/{url}', encode_multipart(BOUNDARY, data),
                                 content_type=MULTIPART_CONTENT, **self.auth(user))

    def create(self, **data):
        return self.form('post', 'vendor/products/', **{'title': 'Cup', 'price': '5', 'stock_qty': 2, **data})

    def test_creates_a_complete_product_in_my_shop(self):
        details = {'specifications': [{'title': 'Made in', 'content': 'Kenya'}],
                   'colors': [{'name': 'Red', 'color_code': '#ff0000'}], 'sizes': [{'name': 'XL', 'price': '7'}]}
        response = self.create(details=details, image=picture(), gallery=[picture('b.png'), picture('c.png')],
                               vendor=self.other.id, featured=True)
        self.assertEqual(response.status_code, 201, response.content)
        cup = Product.objects.get(title='Cup')
        self.assertEqual((cup.vendor, cup.status, cup.featured), (self.shop, 'draft', False))
        self.assertEqual([cup.specifications.count(), cup.colors.count(), cup.sizes.count(), cup.gallery.count()],
                         [1, 1, 1, 2])

    def test_saves_nothing_when_any_part_is_wrong(self):
        for bad in ({'details': {'colors': [{'name': 'x', 'color_code': 'url(x)'}]}},
                    {'details': {'sizes': [{'name': 'x', 'price': '-1'}]}},
                    {'gallery': [SimpleUploadedFile('x.png', b'<script>')]},
                    {'gallery': [picture(f'{n}.png') for n in range(9)]}, {'price': '-3'}, {'status': 'published'}):
            self.assertEqual(self.create(**bad).status_code, 400, bad)
        self.assertFalse(Product.objects.filter(title='Cup').exists())
        Vendor.objects.update(active=True)
        self.assertEqual(self.create(status='published').status_code, 201)

    def test_needs_a_shop(self):
        self.assertEqual(self.form('post', 'vendor/products/', user=self.shopper, title='x').status_code, 403)

    def test_edits_only_my_product_and_only_what_was_sent(self):
        self.create(details={'sizes': [{'name': 'XL', 'price': '7'}], 'colors': [{'name': 'Red', 'color_code': 'red'}]},
                    gallery=[picture()])
        cup = Product.objects.get(title='Cup')
        url = f'vendor/products/{cup.pid}/'
        self.assertEqual(self.form('patch', url, user=self.rival, title='Stolen').status_code, 404)
        stranger = self.mug.gallery.create(image='x.png')
        removed = cup.gallery.get().id
        response = self.form('patch', url, title='Big cup', details={'sizes': [], 'remove_images': [removed, stranger.id]})
        self.assertEqual(response.status_code, 200, response.content)
        cup.refresh_from_db()
        self.assertEqual((cup.title, cup.sizes.count(), cup.colors.count(), cup.gallery.count()), ('Big cup', 0, 1, 0))
        self.assertTrue(self.mug.gallery.filter(pk=stranger.pk).exists())
        too_many = [picture(f'{n}.png') for n in range(8)]
        self.assertEqual(self.form('patch', url, gallery=too_many[:5]).status_code, 200)
        self.assertEqual(self.form('patch', url, title='Nope', gallery=[picture(f'{n}.png') for n in range(4)]).status_code, 400)
        cup.refresh_from_db()
        self.assertEqual((cup.title, cup.gallery.count()), ('Big cup', 5))
        self.assertEqual(self.get(url).json()['title'], 'Big cup')

    def test_deletes_only_my_unsold_product(self):
        self.create()
        cup = Product.objects.get(title='Cup')
        self.assertEqual(self.send('delete', f'vendor/products/{cup.pid}/', user=self.rival).status_code, 404)
        self.assertEqual(self.send('delete', f'vendor/products/{cup.pid}/').status_code, 204)
        sold = self.send('delete', f'vendor/products/{self.mug.pid}/')
        self.assertEqual(sold.status_code, 400)
        self.assertIn('Disabled', sold.content.decode())
        self.assertTrue(Product.objects.filter(pk=self.mug.pk).exists())


class DeliveryTests(VendorTestCase):
    def patch(self, status, user=None, **extra):
        return self.send('patch', f'vendor/orders/{self.order.oid}/', {'delivery_status': status, **extra}, user)

    def test_each_shop_moves_only_its_own_lines(self):
        CartOrder.objects.update(email='ann@a.com')
        with self.captureOnCommitCallbacks(execute=True):
            response = self.patch('shipped', courier='G4S', tracking_number='T1')
            self.patch('shipped')
        self.assertEqual(response.json()['items'][0]['tracking_number'], 'T1')
        self.assertEqual([m.to for m in mail.outbox], [['ann@a.com']])
        self.assertEqual(set(CartOrderItem.objects.values_list('delivery_status', flat=True)), {'shipped', 'pending'})
        self.patch('delivered')
        self.assertEqual(CartOrder.objects.get().order_status, 'pending')  # the other shop has not delivered
        self.patch('delivered', self.rival)
        self.assertEqual(CartOrder.objects.get().order_status, 'fulfilled')

    def test_refusals(self):
        self.assertEqual(self.patch('lost').status_code, 400)
        self.assertEqual(self.patch('shipped', self.shopper).status_code, 403)
        CartOrder.objects.update(order_status='cancelled')
        self.assertEqual(self.patch('shipped').status_code, 400)
        CartOrder.objects.update(order_status='pending', payment_status='pending')
        self.assertEqual(self.patch('shipped').status_code, 404)


class ProductOrderCountTests(VendorTestCase):
    def test_each_product_shows_its_paid_orders(self):
        self.assertEqual(self.get('vendor/products/').json()[0]['orders'], 1)
        CartOrder.objects.update(payment_status='pending')
        self.assertEqual(self.get('vendor/products/').json()[0]['orders'], 0)


class ShopRegisterTests(VendorTestCase):
    PHONE = '0712345678'

    def setUp(self):
        super().setUp()
        cache.clear()  # rate limits are counted there

    def code(self, phone=PHONE):
        PhoneCode.objects.update(sent=timezone.now() - timedelta(minutes=2))
        with patch('vendor.phone.send_sms') as sms:
            response = self.client.post('/api/v1/vendor/register/code/', {'phone': phone})
        self.assertEqual(response.status_code, 200, response.content)
        return re.search(r'\d{6}', sms.call_args.args[1])[0]

    def register(self, user=None, **data):
        data = {'phone': self.PHONE, 'name': 'Fresh', 'full_name': 'New Seller', 'email': 'new@a.com',
                'password': 'Strong-pass-481', 'password2': 'Strong-pass-481', **data}
        return self.client.post('/api/v1/vendor/register/', data, **(self.auth(user) if user else {}))

    def test_a_new_seller_gets_an_account_and_an_unapproved_shop_with_its_own_id(self):
        response = self.register(code=self.code(), active=True, shop_code='x')
        self.assertEqual(response.status_code, 201, response.content)
        shop = Vendor.objects.get(name='Fresh')
        self.assertFalse(shop.active)
        self.assertRegex(shop.code, r'^SP-[2-9A-Z]{6}$')
        self.assertEqual((shop.verified_phone, shop.mobile, shop.user.phone), ('254712345678',) * 3)
        self.assertTrue(shop.user.check_password('Strong-pass-481'))
        self.assertNotIn('access', response.json())
        self.assertNotIn('refresh', response.json())
        self.assertEqual(
            RefreshToken(response.cookies['refresh_token'].value)['vendor_id'],
            shop.id,
        )

    def test_a_signed_in_buyer_can_open_one_shop(self):
        self.assertEqual(self.register(self.shopper, code=self.code()).status_code, 201)
        self.assertEqual(Vendor.objects.get(user=self.shopper).name, 'Fresh')
        self.assertEqual(self.register(self.shopper, name='Again').status_code, 400)

    def test_no_shop_or_account_without_the_right_code(self):
        self.assertEqual(self.register(code='000000').status_code, 400)  # none was sent
        code = self.code()
        wrong = f'{(int(code) + 1) % 10 ** 6:06}'
        for _ in range(5):
            self.assertEqual(self.register(code=wrong).status_code, 400)
        self.assertIn('expired', str(self.register(code=code).json()))  # five tries used it up
        code = self.code()
        PhoneCode.objects.update(sent=timezone.now() - timedelta(minutes=11))
        self.assertEqual(self.register(code=code).status_code, 400)
        self.assertEqual(self.register(code=self.code(), phone='0799999999').status_code, 400)  # another number
        self.assertFalse(User.objects.filter(email='new@a.com').exists())

    def test_a_mistake_in_the_form_does_not_spend_the_code(self):
        code = self.code()
        errors = self.register(code=code, name='  mine ', password2='other').json()
        self.assertEqual(set(errors), {'name', 'password'})  # names are unique, whatever the capitals
        self.assertEqual(self.register(code=code).status_code, 201)
        again = self.register(code=code, name='Second', email='second@a.com')
        self.assertEqual(again.status_code, 400)  # a code opens one shop

    def test_one_shop_per_number(self):
        self.shop.verified_phone = '254712345678'
        self.shop.save()
        self.assertIn('already has a shop', str(self.register(code=self.code()).json()))

    def test_codes_are_not_sent_too_often_and_the_number_must_be_kenyan(self):
        url = '/api/v1/vendor/register/code/'
        self.assertEqual(self.client.post(url, {'phone': '12345'}).status_code, 400)
        for _ in range(5):
            self.code()
        self.assertEqual(self.client.post(url, {'phone': self.PHONE}).status_code, 429)  # within a minute
        PhoneCode.objects.update(sent=timezone.now() - timedelta(minutes=2))
        self.assertEqual(self.client.post(url, {'phone': self.PHONE}).status_code, 429)  # five today

    def test_renaming_keeps_the_id_and_the_proved_number(self):
        before = self.shop.code
        response = self.send('patch', 'vendor/shop/', {'name': 'Renamed', 'code': 'SP-AAAAAA',
                                                       'verified_phone': '254700000000'})
        self.assertEqual(response.status_code, 200)
        self.shop.refresh_from_db()
        self.assertEqual((self.shop.name, self.shop.code, self.shop.verified_phone), ('Renamed', before, None))
        self.assertEqual(self.send('patch', 'vendor/shop/', {'name': 'THEIRS'}).status_code, 400)


class SmsTests(TestCase):
    @override_settings(DEBUG=False, SMS_USERNAME='', SMS_API_KEY='')
    def test_a_live_site_without_keys_says_so_and_prints_no_code(self):
        with self.assertRaises(SmsError):
            send_sms('254712345678', 'code 123456')

    @override_settings(SMS_USERNAME='u', SMS_API_KEY='k')
    def test_a_refused_message_is_an_error(self):
        answer = {'SMSMessageData': {'Recipients': [{'statusCode': 405, 'status': 'InsufficientBalance'}]}}
        with patch('vendor.sms.requests.post') as post:
            post.return_value.json.return_value = answer
            with self.assertRaises(SmsError):
                send_sms('254712345678', 'hi')
        self.assertEqual(post.call_args.kwargs['data']['to'], '+254712345678')
