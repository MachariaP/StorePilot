import tempfile
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.test.client import BOUNDARY, MULTIPART_CONTENT, encode_multipart
from PIL import Image
from rest_framework_simplejwt.tokens import RefreshToken

from store.models import CartOrder, Notification, Product
from userauths.models import User
from vendor.models import Vendor


class CustomerTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='c', email='c@a.com')
        self.other = User.objects.create_user(username='o', email='o@a.com')
        vendor = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop', active=True)
        self.product = Product.objects.create(title='Mug', vendor=vendor, price=100, status='published')

    def auth(self, user=None):
        return {'HTTP_AUTHORIZATION': f'Bearer {RefreshToken.for_user(user or self.user).access_token}'}

    def get(self, url, user=None):
        return self.client.get(url, **self.auth(user))


class OrderTests(CustomerTestCase):
    def test_only_my_paid_orders(self):
        mine = CartOrder.objects.create(buyer=self.user, payment_status='paid')
        draft = CartOrder.objects.create(buyer=self.user)
        theirs = CartOrder.objects.create(buyer=self.other, payment_status='paid')
        self.assertEqual([o['oid'] for o in self.get('/api/v1/customer/orders/').json()], [mine.oid])
        self.assertEqual(self.get(f'/api/v1/customer/orders/{mine.oid}/').status_code, 200)
        for hidden in (draft, theirs):
            self.assertEqual(self.get(f'/api/v1/customer/orders/{hidden.oid}/').status_code, 404)
        self.assertEqual(self.client.get('/api/v1/customer/orders/').status_code, 401)


class ProfileTests(CustomerTestCase):
    def test_shows_my_own_profile_without_secrets(self):
        response = self.get('/api/v1/user/profile/')
        self.assertEqual(response.json()['user']['email'], 'c@a.com')
        self.assertNotIn('password', response.content.decode())
        self.assertEqual(self.client.get('/api/v1/user/profile/').status_code, 401)


class WishlistTests(CustomerTestCase):
    def toggle(self, user=None, **data):
        return self.client.post('/api/v1/customer/wishlist/', {'product_id': self.product.id, **data},
                                **self.auth(user))

    def test_posting_adds_then_removes_and_stays_private(self):
        self.assertEqual(self.toggle(user_id=self.other.id).status_code, 201)
        self.assertEqual(len(self.get('/api/v1/customer/wishlist/').json()), 1)
        self.assertEqual(self.get('/api/v1/customer/wishlist/', self.other).json(), [])
        self.assertEqual(self.toggle().status_code, 200)
        self.assertEqual(self.get('/api/v1/customer/wishlist/').json(), [])

    def test_refuses_guests_and_unpublished_products(self):
        self.assertEqual(self.client.post('/api/v1/customer/wishlist/', {'product_id': 1}).status_code, 401)
        Product.objects.update(status='draft')
        self.assertEqual(self.toggle().status_code, 400)


class NotificationTests(CustomerTestCase):
    def test_lists_my_unread_ones_and_marks_them(self):
        order = CartOrder.objects.create(buyer=self.user)
        mine = Notification.objects.create(user=self.user, order=order)
        theirs = Notification.objects.create(user=self.other)
        url = '/api/v1/customer/notifications/'
        self.assertEqual([(n['id'], n['oid']) for n in self.get(url).json()], [(mine.id, order.oid)])
        self.assertEqual(self.client.post(f'{url}{theirs.id}/seen/', **self.auth()).status_code, 404)
        self.assertEqual(self.client.get(f'{url}{mine.id}/seen/', **self.auth()).status_code, 405)
        self.assertEqual(self.client.post(f'{url}{mine.id}/seen/', **self.auth()).status_code, 200)
        self.assertEqual(self.get(url).json(), [])
        theirs.refresh_from_db()
        self.assertFalse(theirs.seen)


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ProfileUpdateTests(CustomerTestCase):
    def patch(self, **data):
        return self.client.patch('/api/v1/user/profile/', encode_multipart(BOUNDARY, data),
                                 content_type=MULTIPART_CONTENT, **self.auth())

    def test_changes_my_details_and_picture_only(self):
        picture = BytesIO()
        Image.new('RGB', (4, 4)).save(picture, 'PNG')
        pid = self.user.profile.pid
        response = self.patch(full_name='Ann', city='Nairobi', pid='hijack', user=self.other.id,
                              image=SimpleUploadedFile('me.png', picture.getvalue()))
        self.assertEqual(response.status_code, 200)
        profile = type(self.user.profile).objects.get(user=self.user)
        self.assertEqual((profile.full_name, profile.city, profile.pid), ('Ann', 'Nairobi', pid))
        self.assertIn('me', profile.image.name)

    def test_refuses_what_is_not_a_small_picture(self):
        for name, body in (('x.png', b'<script>'), ('x.svg', b'<svg/>'), ('big.png', b'0' * 3_000_000)):
            self.assertEqual(self.patch(image=SimpleUploadedFile(name, body)).status_code, 400)


class SummaryTests(CustomerTestCase):
    def test_counts_only_my_own(self):
        CartOrder.objects.create(buyer=self.user, payment_status='paid')
        CartOrder.objects.create(buyer=self.other, payment_status='paid')
        Notification.objects.create(user=self.user)
        self.assertEqual(self.get('/api/v1/customer/summary/').json(), {'orders': 1, 'wishlist': 0, 'notifications': 1})


class RefundRequestTests(CustomerTestCase):
    def ask(self, order, user=None):
        return self.client.post(f'/api/v1/customer/orders/{order.oid}/refund/', {'reason': 'Broken'}, **self.auth(user))

    def test_only_my_paid_order_and_one_open_request(self):
        order = CartOrder.objects.create(buyer=self.user, payment_status='paid')
        self.assertEqual(self.ask(order, self.other).status_code, 404)
        self.assertEqual(self.ask(order).status_code, 201)
        self.assertEqual(self.ask(order).status_code, 400)
        data = self.get(f'/api/v1/customer/orders/{order.oid}/').json()
        self.assertEqual((data['refund']['status'], data['payment_status']), ('requested', 'paid'))
        self.assertEqual(self.ask(CartOrder.objects.create(buyer=self.user)).status_code, 404)
