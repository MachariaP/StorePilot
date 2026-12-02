from rest_framework import serializers

from store.models import CartOrder, CartOrderItem, Coupon, Notification, Review
from userauths.serializers import small_picture

from .models import Vendor


class VendorItemSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source='product.title')

    class Meta:
        model = CartOrderItem
        fields = ['id', 'title', 'qty', 'size', 'color', 'price', 'subtotal', 'shipping_amount', 'saved']


class VendorOrderSerializer(serializers.ModelSerializer):
    """One shop's view of an order: only its lines and amounts, plus where to deliver."""

    items = VendorItemSerializer(many=True, source='my_items')
    subtotal = serializers.SerializerMethodField()
    shipping_amount = serializers.SerializerMethodField()
    saved = serializers.SerializerMethodField()
    earned = serializers.SerializerMethodField()

    class Meta:
        model = CartOrder
        fields = ['oid', 'date', 'payment_status', 'order_status', 'full_name', 'email', 'mobile', 'address',
                  'city', 'state', 'country', 'items', 'subtotal', 'shipping_amount', 'saved', 'earned']

    def _sum(self, order, field):
        return sum(getattr(item, field) for item in order.my_items)

    def get_subtotal(self, order):
        return f'{self._sum(order, "subtotal"):.2f}'

    def get_shipping_amount(self, order):
        return f'{self._sum(order, "shipping_amount"):.2f}'

    def get_saved(self, order):
        return f'{self._sum(order, "saved"):.2f}'

    def get_earned(self, order):
        return f'{self._sum(order, "subtotal") + self._sum(order, "shipping_amount") - self._sum(order, "saved"):.2f}'


class VendorReviewSerializer(serializers.ModelSerializer):
    product = serializers.CharField(source='product.title', read_only=True)
    writer = serializers.SerializerMethodField()
    reply = serializers.CharField(max_length=2000, allow_blank=True)

    class Meta:
        model = Review
        fields = ['id', 'product', 'writer', 'review', 'rating', 'reply', 'active', 'date']
        read_only_fields = ['review', 'rating', 'active', 'date']  # a shop may only reply

    def get_writer(self, review):
        return review.profile.full_name if review.profile else 'A shopper'


class VendorCouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = ['id', 'code', 'discount', 'active', 'date']  # not who used it

    def validate_code(self, code):
        taken = Coupon.objects.filter(vendor=self.context['request'].user.vendor, code=code)
        if taken.exclude(pk=getattr(self.instance, 'pk', None)).exists():
            raise serializers.ValidationError('You already have a coupon with this code.')
        return code


class VendorNotificationSerializer(serializers.ModelSerializer):
    oid = serializers.CharField(source='order.oid', default=None)
    item = serializers.CharField(source='order_item.product.title', default=None)
    qty = serializers.IntegerField(source='order_item.qty', default=None)

    class Meta:
        model = Notification
        fields = ['id', 'oid', 'item', 'qty', 'seen', 'date']


class ShopSerializer(serializers.ModelSerializer):
    image = serializers.ImageField(required=False, validators=[small_picture])

    class Meta:
        model = Vendor
        fields = ['id', 'name', 'description', 'mobile', 'image', 'slug', 'active', 'date']
        read_only_fields = ['slug', 'active', 'date']  # approval is the platform's decision
