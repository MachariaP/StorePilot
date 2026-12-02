from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import ProtectedError
from django.test import TestCase

from userauths.models import User
from userauths.serializers import MyTokenObtainPairSerializer
from vendor.models import Vendor

from .models import CartOrder, CartOrderItem, Category, Coupon, Product, Review, Size


class CatalogTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='shop', email='shop@a.com')
        self.vendor = Vendor.objects.create(user=self.user, name='My Shop', active=True)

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

    def test_product_page_edits_its_images_specs_sizes_and_colours(self):
        product = Product.objects.create(title='Shirt', vendor=self.vendor)
        Size.objects.create(product=product, name='XL', price=25)
        self.client.force_login(User.objects.create_superuser(username='boss', email='boss@a.com'))
        response = self.client.get(f'/admin/store/product/{product.id}/change/')
        for prefix in ('gallery', 'specifications', 'sizes', 'colors'):
            self.assertContains(response, f'{prefix}-TOTAL_FORMS')

    def test_sales_records_survive_deletions(self):
        buyer = User.objects.create_user(username='buy', email='buy@a.com')
        product = Product.objects.create(title='Hat', vendor=self.vendor)
        order = CartOrder.objects.create(buyer=buyer)
        CartOrderItem.objects.create(order=order, product=product, vendor=self.vendor)
        buyer.delete()
        order.refresh_from_db()
        self.assertIsNone(order.buyer)
        with self.assertRaises(ProtectedError):
            product.delete()

    def test_cart_and_order_admin_pages_load(self):
        self.client.force_login(User.objects.create_superuser(username='boss', email='boss@a.com'))
        for page in ('cart', 'cartorder', 'cartorderitem'):
            self.assertEqual(self.client.get(f'/admin/store/{page}/add/').status_code, 200)

    def test_rating_averages_approved_reviews_only(self):
        product = Product.objects.create(title='Cup', vendor=self.vendor)

        def rating():
            product.refresh_from_db()
            return float(product.rating)

        Review.objects.create(product=product, review='ok', rating=4, active=True)
        low = Review.objects.create(product=product, review='meh', rating=1)
        self.assertEqual(rating(), 4.0)
        low.active = True
        low.save()
        self.assertEqual(rating(), 2.5)
        low.delete()
        self.assertEqual(rating(), 4.0)

    def test_coupons_are_limited_and_unique_per_shop(self):
        Coupon.objects.create(vendor=self.vendor, code='SAVE')
        with self.assertRaises(ValidationError):
            Coupon(vendor=self.vendor, code='BIG', discount=101).full_clean()
        with self.assertRaises(IntegrityError):
            Coupon.objects.create(vendor=self.vendor, code='SAVE')

    def test_feedback_admin_pages_load(self):
        self.client.force_login(User.objects.create_superuser(username='boss', email='boss@a.com'))
        for page in ('productfaq', 'review', 'wishlist', 'notification', 'coupon'):
            self.assertEqual(self.client.get(f'/admin/store/{page}/add/').status_code, 200)
