from django.core.exceptions import ValidationError
from django.test import TestCase

from userauths.models import User
from userauths.serializers import MyTokenObtainPairSerializer
from vendor.models import Vendor

from .models import Category, Product


class CatalogTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='shop', email='shop@a.com')
        self.vendor = Vendor.objects.create(user=self.user, name='My Shop')

    def test_slugs_stay_unique_and_stock_flag_follows_quantity(self):
        category = Category.objects.create(title='Toys')
        first, second = (Product.objects.create(title='Red Ball', vendor=self.vendor, category=category)
                         for _ in range(2))
        self.assertEqual((first.slug, second.slug), ('red-ball', 'red-ball-2'))
        first.stock_qty = 0
        first.save()
        self.assertFalse(first.in_stock)
        category.delete()
        first.refresh_from_db()  # the product survives its category
        self.assertIsNone(first.category)

    def test_negative_prices_are_rejected(self):
        with self.assertRaises(ValidationError):
            Product(title='Bad', vendor=self.vendor, price=-1).full_clean()

    def test_admin_pages_load_and_token_names_the_vendor(self):
        self.client.force_login(User.objects.create_superuser(username='boss', email='boss@a.com'))
        for page in ('store/category', 'store/product', 'vendor/vendor'):
            self.assertEqual(self.client.get(f'/admin/{page}/add/').status_code, 200)
        self.assertEqual(MyTokenObtainPairSerializer.get_token(self.user)['vendor_id'], self.vendor.id)
