from rest_framework import serializers

from store.models import CartOrder, CartOrderItem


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
