from django.test import TestCase
from rest_framework_simplejwt.tokens import RefreshToken

from store.models import CartOrder, Notification, Product
from userauths.models import User
from vendor.models import Vendor


class CustomerTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='c', email='c@a.com')
        self.other = User.objects.create_user(username='o', email='o@a.com')
        vendor = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop')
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
