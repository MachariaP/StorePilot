from django.test import TestCase
from rest_framework_simplejwt.tokens import RefreshToken

from userauths.models import User
from vendor.models import Vendor

from .models import Product, Review


class ReviewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='r', email='r@a.com')
        vendor = Vendor.objects.create(user=User.objects.create_user(username='v', email='v@a.com'), name='Shop')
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
