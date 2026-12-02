import json

from django.test import TestCase

from userauths.models import User
from vendor.models import Vendor

from . import serializers
from .models import Cart, CartOrder, CartOrderItem, Color, Coupon, Gallery, Product, ProductFaq, Review, Wishlist


class SerializerSafetyTests(TestCase):
    def setUp(self):
        owner = User.objects.create_user(username='own', email='owner@secret.test', password='a-long-test-passphrase')
        buyer = User.objects.create_user(username='buy', email='buyer@secret.test', password='a-long-test-passphrase')
        vendor = Vendor.objects.create(user=owner, name='Shop', active=True)
        self.product = Product.objects.create(title='Mug', vendor=vendor)
        Color.objects.create(product=self.product, name='Red', color_code='red')
        Gallery.objects.create(product=self.product)
        Gallery.objects.create(product=self.product, active=False)
        review = Review.objects.create(product=self.product, user=buyer, review='Good', rating=5, active=True)
        order = CartOrder.objects.create(buyer=buyer)
        order.vendor.add(vendor)
        item = CartOrderItem.objects.create(order=order, product=self.product, vendor=vendor)
        coupon = Coupon.objects.create(vendor=vendor, code='SAVE')
        coupon.used_by.add(buyer)
        self.cases = {
            serializers.ProductSerializer: self.product,
            serializers.CartSerializer: Cart.objects.create(product=self.product, user=buyer, cart_id='c1'),
            serializers.CartOrderSerializer: order,
            serializers.CartOrderItemSerializer: item,
            serializers.ReviewSerializer: review,
            serializers.ProductFaqSerializer: ProductFaq.objects.create(
                product=self.product, user=buyer, email='asker@secret.test', question='Big?'),
            serializers.WishlistSerializer: Wishlist.objects.create(user=buyer, product=self.product),
            serializers.CouponSerializer: coupon,
        }

    def test_no_account_secrets_leave_the_server(self):
        for serializer, instance in self.cases.items():
            text = json.dumps(serializer(instance).data)
            for secret in ('secret.test', 'pbkdf2', 'password', 'is_superuser', 'used_by'):
                self.assertNotIn(secret, text, f'{serializer.__name__} exposes {secret}')

    def test_product_carries_its_details(self):
        data = serializers.ProductSerializer(self.product).data
        self.assertEqual(data['vendor']['name'], 'Shop')
        self.assertEqual(data['color'][0]['name'], 'Red')
        self.assertEqual(len(data['gallery']), 1)  # the inactive image is hidden
        self.assertEqual((data['rating_count'], data['product_rating']), (1, '5.00'))
