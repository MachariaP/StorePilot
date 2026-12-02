from django.test import TestCase
from rest_framework_simplejwt.tokens import RefreshToken

from userauths.models import User
from vendor.models import Vendor

from .models import Product, Review


class ReviewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='r', email='r@a.com')
        vendor = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop', active=True)
        self.product = Product.objects.create(title='Mug', vendor=vendor, price=100)
        self.url = f'/api/v1/reviews/{self.product.id}/'

    def test_lists_only_approved_reviews_without_account_details(self):
        Review.objects.create(user=self.user, product=self.product, review='Good', rating=4, active=True)
        Review.objects.create(user=self.user, product=self.product, review='Hidden', rating=1)
        response = self.client.get(self.url)
        self.assertEqual([r['review'] for r in response.json()], ['Good'])
        self.assertNotIn('r@a.com', response.content.decode())
        Product.objects.update(status=Product.Status.DRAFT)
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def post(self, signed_in=True, **data):
        auth = {'HTTP_AUTHORIZATION': f'Bearer {RefreshToken.for_user(self.user).access_token}'} if signed_in else {}
        return self.client.post(self.url, {'rating': 5, 'review': 'Great', **data}, **auth)

    def test_a_signed_in_user_reviews_once_and_waits_for_approval(self):
        other = User.objects.create_user(username='o', email='o@a.com')
        self.assertEqual(self.post(user=other.id, user_id=other.id, active=True).status_code, 201)
        review = Review.objects.get()
        self.assertEqual((review.user, review.active), (self.user, False))
        self.assertEqual(self.post().status_code, 400)

    def test_refuses_guests_and_bad_input(self):
        self.assertEqual(self.post(signed_in=False).status_code, 401)
        for bad in ({'rating': 0}, {'rating': 6}, {'review': ''}):
            self.assertEqual(self.post(**bad).status_code, 400)
        self.assertFalse(Review.objects.exists())
