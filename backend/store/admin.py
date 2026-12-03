from django.contrib import admin, messages
from rest_framework.exceptions import APIException

from .models import (
    Cart,
    CartOrder,
    CartOrderItem,
    Category,
    Color,
    Coupon,
    FlashSale,
    Gallery,
    Notification,
    Product,
    ProductFaq,
    RefundRequest,
    Review,
    Size,
    Specification,
    Tax,
    Wishlist,
)
from .payments import refund, reject_refund


def inline(model_class):
    return type(f'{model_class.__name__}Inline', (admin.TabularInline,), {'model': model_class, 'extra': 0})


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['title', 'parent', 'slug', 'active']
    list_filter = ['active', 'parent']
    search_fields = ['title']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    inlines = [inline(model) for model in (Gallery, Specification, Size, Color)]
    list_editable = ['featured']
    list_display = ['title', 'vendor', 'category', 'price', 'stock_qty', 'in_stock', 'status', 'featured']
    list_filter = ['status', 'featured', 'in_stock', 'category', 'date']
    search_fields = ['title', 'pid', 'vendor__name']


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['cart_id', 'product', 'user', 'qty', 'total', 'date']
    list_filter = ['date']
    search_fields = ['cart_id', 'product__title', 'user__email']


@admin.register(CartOrder)
class CartOrderAdmin(admin.ModelAdmin):
    inlines = [inline(CartOrderItem)]
    list_display = ['oid', 'full_name', 'total', 'payment_status', 'order_status', 'date']
    list_filter = ['payment_status', 'order_status', 'date']
    search_fields = ['oid', 'full_name', 'email']


@admin.register(CartOrderItem)
class CartOrderItemAdmin(admin.ModelAdmin):
    list_display = ['oid', 'order', 'product', 'vendor', 'qty', 'total', 'date']
    list_filter = ['date']
    search_fields = ['oid', 'order__oid', 'product__title']


@admin.register(ProductFaq)
class ProductFaqAdmin(admin.ModelAdmin):
    list_display = ['question', 'product', 'email', 'active', 'date']
    list_filter = ['active', 'date']
    search_fields = ['question', 'product__title']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'rating', 'active', 'date']
    list_filter = ['active', 'rating']
    search_fields = ['review', 'product__title']

    def delete_queryset(self, request, queryset):
        for review in queryset:  # one by one, so each product's rating updates
            review.delete()


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'date']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'user', 'vendor', 'seen', 'date']
    list_filter = ['seen']


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ['code', 'vendor', 'discount', 'expires', 'max_uses', 'active', 'date']
    list_filter = ['active']
    search_fields = ['code', 'vendor__name']


@admin.register(Tax)
class TaxAdmin(admin.ModelAdmin):
    list_display = ['country', 'rate', 'active']
    list_editable = ['rate', 'active']


@admin.register(RefundRequest)
class RefundRequestAdmin(admin.ModelAdmin):
    list_display = ['order', 'amount', 'paid_by', 'status', 'date']
    list_filter = ['status']
    search_fields = ['order__oid', 'order__email']
    readonly_fields = ['status', 'decided']
    actions = ['refund_card', 'record_manual', 'reject']

    @admin.display(description='Amount')
    def amount(self, request):
        return f'KSh {request.order.total}'

    @admin.display(description='Paid by')
    def paid_by(self, request):
        return request.order.get_payment_method_display() or 'Unknown'

    def _run(self, http, queryset, work, done):
        for item in queryset:
            try:
                work(item)
                self.message_user(http, f'{item}: {done}')
            except APIException as error:
                self.message_user(http, f'{item}: {error.detail}', messages.ERROR)

    @admin.action(description='Send the money back to the card now', permissions=['change'])
    def refund_card(self, http, queryset):
        if queryset.count() != 1:  # real money: one at a time
            return self.message_user(http, 'Choose one request at a time.', messages.ERROR)
        self._run(http, queryset, lambda item: refund(item, by_card=True), 'refunded')

    @admin.action(description='I have sent the money back myself (reference saved)', permissions=['change'])
    def record_manual(self, http, queryset):
        self._run(http, queryset, lambda item: refund(item, by_card=False), 'recorded as refunded')

    @admin.action(description='Reject (response saved)', permissions=['change'])
    def reject(self, http, queryset):
        self._run(http, queryset, reject_refund, 'rejected')


@admin.register(FlashSale)
class FlashSaleAdmin(admin.ModelAdmin):
    list_display = ['title', 'percent', 'starts', 'ends', 'active']
    list_filter = ['active']
    filter_horizontal = ['products']
