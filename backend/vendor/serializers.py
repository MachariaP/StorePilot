from django.db import transaction
from rest_framework import serializers

from store.models import (
    CartOrder,
    CartOrderItem,
    Category,
    Color,
    Coupon,
    Gallery,
    Notification,
    Product,
    Review,
    Size,
    Specification,
)
from store.serializers import ProductSerializer
from userauths.serializers import small_picture

from .models import Vendor

MAX_PICTURES = 8


class VendorItemSerializer(serializers.ModelSerializer):
    title = serializers.CharField(source='product.title')

    class Meta:
        model = CartOrderItem
        fields = ['id', 'title', 'qty', 'size', 'color', 'price', 'subtotal', 'shipping_amount', 'saved',
                  'delivery_status', 'courier', 'tracking_number']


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
        fields = ['id', 'code', 'discount', 'expires', 'max_uses', 'active', 'date']  # not who used it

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
        fields = ['id', 'code', 'name', 'description', 'mobile', 'image', 'slug', 'active', 'verified_phone', 'date']
        read_only_fields = ['slug', 'active', 'verified_phone', 'date']  # approval is the platform's decision

    def validate_name(self, name):
        name = ' '.join(name.split())
        if Vendor.objects.filter(name__iexact=name).exclude(pk=getattr(self.instance, 'pk', None)).exists():
            raise serializers.ValidationError('Another shop already uses this name.')
        return name


class PhoneSerializer(serializers.Serializer):
    phone = serializers.RegexField(r'^(\+?254|0)[17]\d{8}$', error_messages={
        'invalid': 'Enter a Kenyan mobile number, for example 0712345678.'})

    def validate_phone(self, phone):
        return '254' + phone[-9:]


class PhoneCodeSerializer(PhoneSerializer):
    code = serializers.RegexField(r'^\d{6}$', error_messages={'invalid': 'Enter the 6 digits from the text message.'})


class SpecificationInput(serializers.ModelSerializer):
    class Meta:
        model = Specification
        fields = ['title', 'content']


class ColorInput(serializers.ModelSerializer):
    # Goes into the page's styles: a hex value or a plain colour name only
    color_code = serializers.RegexField(r'^(#[0-9a-fA-F]{3,8}|[a-zA-Z]+)$', max_length=30)

    class Meta:
        model = Color
        fields = ['name', 'color_code']


class SizeInput(serializers.ModelSerializer):
    class Meta:
        model = Size
        fields = ['name', 'price']


class ProductDetailsInput(serializers.Serializer):
    specifications = SpecificationInput(many=True, required=False, max_length=30)
    colors = ColorInput(many=True, required=False, max_length=30)
    sizes = SizeInput(many=True, required=False, max_length=30)
    remove_images = serializers.ListField(child=serializers.IntegerField(), required=False)


class ProductInputSerializer(serializers.ModelSerializer):
    """What a shop may set. Sent as a form, with the lists as JSON in `details`."""

    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.filter(active=True), required=False, allow_null=True)
    image = serializers.ImageField(required=False, validators=[small_picture])
    gallery = serializers.ListField(
        child=serializers.ImageField(validators=[small_picture]), required=False, write_only=True)
    details = serializers.JSONField(binary=True, required=False, write_only=True)

    class Meta:
        model = Product
        fields = ['pid', 'title', 'description', 'category', 'price', 'old_price', 'shipping_amount',
                  'stock_qty', 'status', 'image', 'gallery', 'details']
        read_only_fields = ['pid']

    def validate_status(self, status):
        if status == Product.Status.PUBLISHED and not self.context['request'].user.vendor.active:
            raise serializers.ValidationError('Your shop must be approved before products can be published.')
        return status

    def validate_details(self, value):
        details = ProductDetailsInput(data=value)
        details.is_valid(raise_exception=True)
        return details.validated_data

    def validate(self, attrs):
        # A new product defaults to published in the model, which an unapproved shop may not do
        if not self.instance and 'status' not in attrs:
            attrs['status'] = Product.Status.DRAFT
        if len(attrs.get('gallery', [])) > MAX_PICTURES:
            raise serializers.ValidationError({'gallery': f'Up to {MAX_PICTURES} pictures.'})
        return attrs

    def _save_lists(self, product, details, gallery):
        for key, model in (('specifications', Specification), ('colors', Color), ('sizes', Size)):
            if key in details:  # a list that was sent replaces the old one
                model.objects.filter(product=product).delete()
                model.objects.bulk_create(model(product=product, **row) for row in details[key])
        for image in gallery:
            Gallery.objects.create(product=product, image=image)

    @transaction.atomic  # all of it is saved, or none
    def create(self, data):
        details, gallery = data.pop('details', {}), data.pop('gallery', [])
        product = super().create(data)
        self._save_lists(product, details, gallery)
        return product

    @transaction.atomic
    def update(self, product, data):
        details, gallery = data.pop('details', {}), data.pop('gallery', [])
        product = super().update(product, data)
        remove = details.get('remove_images', [])
        Gallery.objects.filter(product=product, pk__in=remove).delete()  # only this product's pictures
        if product.gallery.count() + len(gallery) > MAX_PICTURES:
            raise serializers.ValidationError({'gallery': f'Up to {MAX_PICTURES} pictures.'})
        self._save_lists(product, details, gallery)
        return product


class DeliveryInput(serializers.Serializer):
    delivery_status = serializers.ChoiceField(choices=CartOrderItem.Delivery.choices)
    courier = serializers.CharField(max_length=100, required=False, allow_blank=True)
    tracking_number = serializers.CharField(max_length=100, required=False, allow_blank=True)


class VendorProductSerializer(ProductSerializer):
    orders = serializers.IntegerField(read_only=True, default=0)  # paid orders containing the product
    show_offers = False

    class Meta(ProductSerializer.Meta):
        fields = [*ProductSerializer.Meta.fields, 'orders']
