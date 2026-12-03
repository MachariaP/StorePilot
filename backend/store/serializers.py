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
from .offers import percents, reduced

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


class CategoryListSerializer(CategorySerializer):
    product_count = serializers.IntegerField()  # on sale now

    class Meta(CategorySerializer.Meta):
        fields = [*CategorySerializer.Meta.fields, 'product_count']


class VendorSerializer(ReadOnlySerializer):
    class Meta:
        model = Vendor
        fields = ['id', 'code', 'name', 'image', 'description', 'mobile', 'slug', 'date']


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

    show_offers = True  # a shop editing its product must see the price it set

    def to_representation(self, product):
        data = super().to_representation(product)
        if not self.show_offers:
            return data
        if 'offers' not in self.context:  # looked up once per response
            self.context['offers'] = percents()
        percent = self.context['offers'].get(product.pk)
        data['sale_percent'] = percent or 0
        if percent:
            data['old_price'] = data['price']
            data['price'] = f"{reduced(data['price'], percent):.2f}"
            data['size'] = [{**size, 'price': f"{reduced(size['price'], percent):.2f}"} for size in data['size']]
        return data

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
                  'initial_total', 'saved', 'delivery_status', 'courier', 'tracking_number', 'date']


class CartOrderSerializer(ReadOnlySerializer):
    """Holds contact details: only serve an order to its buyer or its vendors."""

    items = CartOrderItemSerializer(many=True)
    refund = serializers.SerializerMethodField()

    class Meta:
        model = CartOrder
        fields = ['id', 'oid', 'vendor', 'items', *AMOUNTS, 'initial_total', 'saved', 'payment_status',
                  'order_status', 'full_name', 'email', 'mobile', 'address', 'city', 'state', 'country', 'date', 'refund']

    def get_refund(self, order):
        latest = next(iter(order.refunds.all()), None)  # newest first
        return latest and {'status': latest.status, 'response': latest.response}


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


class CartInputSerializer(serializers.Serializer):
    """What a shopper may choose. Prices and the account are not accepted from the browser."""

    cart_id = serializers.CharField(min_length=20, max_length=100)  # unguessable, made by the frontend
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.on_sale(), source='product')
    qty = serializers.IntegerField(min_value=1)
    size = serializers.CharField(required=False, allow_blank=True, max_length=100)
    color = serializers.CharField(required=False, allow_blank=True, max_length=100)
    country = serializers.CharField(required=False, allow_blank=True, max_length=100)

    def validate(self, attrs):
        product = attrs['product']
        if attrs['qty'] > product.stock_qty:
            raise serializers.ValidationError({'qty': f'Only {product.stock_qty} in stock.'})
        attrs['chosen_size'] = None
        for field, label, choices in (('size', 'size', product.sizes), ('color', 'colour', product.colors)):
            if not attrs.get(field) and choices.exists():
                raise serializers.ValidationError({field: f'Please choose a {label}.'})
        if attrs.get('size'):
            attrs['chosen_size'] = product.sizes.filter(name=attrs['size']).first()
            if not attrs['chosen_size']:
                raise serializers.ValidationError({'size': 'This product does not come in that size.'})
        if attrs.get('color') and not product.colors.filter(name=attrs['color']).exists():
            raise serializers.ValidationError({'color': 'This product does not come in that colour.'})
        return attrs


class OrderInputSerializer(serializers.Serializer):
    cart_id = serializers.CharField(min_length=20, max_length=100)
    full_name = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    mobile = serializers.CharField(max_length=100)
    address = serializers.CharField(max_length=100)
    city = serializers.CharField(max_length=100)
    state = serializers.CharField(max_length=100)
    country = serializers.CharField(max_length=100)


class ApplyCouponSerializer(serializers.Serializer):
    order_id = serializers.CharField(max_length=22)
    coupon_code = serializers.CharField(max_length=1000)


class VerifyPaymentSerializer(serializers.Serializer):
    order_id = serializers.CharField(max_length=22)
    session_id = serializers.CharField(max_length=1000)


class MpesaSerializer(serializers.Serializer):
    phone = serializers.RegexField(r'^(\+?254|0)[17]\d{8}$', error_messages={
        'invalid': 'Enter a Safaricom number such as 0712345678.'})

    def validate_phone(self, phone):
        return '254' + phone[-9:]


class ReviewInputSerializer(serializers.Serializer):
    rating = serializers.IntegerField(min_value=1, max_value=5)
    review = serializers.CharField(max_length=2000)


class ProductFilterSerializer(serializers.Serializer):
    category = serializers.SlugField(required=False, allow_blank=True, max_length=500)
    min_price = serializers.DecimalField(required=False, max_digits=12, decimal_places=2, min_value=0)
    max_price = serializers.DecimalField(required=False, max_digits=12, decimal_places=2, min_value=0)
    in_stock = serializers.BooleanField(required=False)
    sort = serializers.ChoiceField(required=False, choices=['featured', 'newest', 'price', '-price', 'rating'])


class RefundInput(serializers.Serializer):
    reason = serializers.CharField(max_length=1000)
