"""What the API sends about the store.

Fields are listed one by one and nesting is explicit: "__all__" with a depth
would follow vendors and orders into user accounts, password hashes included.
Everything is read-only until a view needs to accept input.
"""
from rest_framework import serializers

from userauths.models import Profile
from vendor.models import Vendor

from .models import (
    Cart,
    CartOrder,
    CartOrderItem,
    Category,
    Color,
    Coupon,
    Gallery,
    Notification,
    Product,
    ProductFaq,
    Review,
    Size,
    Specification,
    Wishlist,
)

AMOUNTS = ['subtotal', 'shipping_amount', 'tax_fee', 'service_fee', 'total']


class ReadOnlySerializer(serializers.ModelSerializer):
    def get_fields(self):
        fields = super().get_fields()
        for field in fields.values():
            field.read_only = True
            field.required = False
            field.validators = []
            if hasattr(field, 'queryset'):
                field.queryset = None
        return fields


class CategorySerializer(ReadOnlySerializer):
    class Meta:
        model = Category
        fields = ['id', 'title', 'image', 'slug']


class VendorSerializer(ReadOnlySerializer):
    class Meta:
        model = Vendor
        fields = ['id', 'name', 'image', 'description', 'mobile', 'slug', 'date']


class GallerySerializer(ReadOnlySerializer):
    class Meta:
        model = Gallery
        fields = ['id', 'gid', 'image']


class SpecificationSerializer(ReadOnlySerializer):
    class Meta:
        model = Specification
        fields = ['id', 'title', 'content']


class SizeSerializer(ReadOnlySerializer):
    class Meta:
        model = Size
        fields = ['id', 'name', 'price']


class ColorSerializer(ReadOnlySerializer):
    class Meta:
        model = Color
        fields = ['id', 'name', 'color_code']


class ProductSerializer(ReadOnlySerializer):
    category = CategorySerializer()
    vendor = VendorSerializer()
    gallery = serializers.SerializerMethodField()
    # Names the course's React code expects
    specification = SpecificationSerializer(source='specifications', many=True)
    size = SizeSerializer(source='sizes', many=True)
    color = ColorSerializer(source='colors', many=True)
    product_rating = serializers.DecimalField(source='rating', max_digits=3, decimal_places=2)
    rating_count = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'pid', 'slug', 'title', 'image', 'description', 'category', 'vendor',
            'price', 'old_price', 'shipping_amount', 'stock_qty', 'in_stock', 'status',
            'featured', 'views', 'rating', 'product_rating', 'rating_count',
            'gallery', 'specification', 'size', 'color', 'date',
        ]

    def get_gallery(self, product):
        images = [image for image in product.gallery.all() if image.active]  # uses the prefetch
        return GallerySerializer(images, many=True, context=self.context).data

    def get_rating_count(self, product):
        return sum(review.active for review in product.reviews.all())


class CartSerializer(ReadOnlySerializer):
    product = ProductSerializer()

    class Meta:
        model = Cart
        fields = ['id', 'cart_id', 'product', 'qty', 'price', *AMOUNTS, 'country', 'size', 'color', 'date']


class CartOrderItemSerializer(ReadOnlySerializer):
    product = ProductSerializer()

    class Meta:
        model = CartOrderItem
        fields = ['id', 'oid', 'order', 'product', 'vendor', 'qty', 'color', 'size', 'price', *AMOUNTS,
                  'initial_total', 'saved', 'date']


class CartOrderSerializer(ReadOnlySerializer):
    """Holds contact details: only serve an order to its buyer or its vendors."""

    items = CartOrderItemSerializer(many=True)

    class Meta:
        model = CartOrder
        fields = ['id', 'oid', 'vendor', 'items', *AMOUNTS, 'initial_total', 'saved', 'payment_status',
                  'order_status', 'full_name', 'email', 'mobile', 'address', 'city', 'state', 'country', 'date']


class ReviewerSerializer(ReadOnlySerializer):
    class Meta:
        model = Profile
        fields = ['full_name', 'image']


class ReviewSerializer(ReadOnlySerializer):
    profile = ReviewerSerializer()

    class Meta:
        model = Review
        fields = ['id', 'product', 'profile', 'review', 'reply', 'rating', 'date']


class ProductFaqSerializer(ReadOnlySerializer):
    class Meta:
        model = ProductFaq
        fields = ['id', 'product', 'question', 'answer', 'date']  # not the asker's email


class WishlistSerializer(ReadOnlySerializer):
    product = ProductSerializer()

    class Meta:
        model = Wishlist
        fields = ['id', 'product', 'date']


class CouponSerializer(ReadOnlySerializer):
    class Meta:
        model = Coupon
        fields = ['id', 'vendor', 'code', 'discount', 'active', 'date']  # not who used it


class NotificationSerializer(ReadOnlySerializer):
    class Meta:
        model = Notification
        fields = ['id', 'order', 'order_item', 'seen', 'date']
