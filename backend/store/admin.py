from django.contrib import admin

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
    Tax,
    Wishlist,
)


def inline(model_class):
    return type(f'{model_class.__name__}Inline', (admin.TabularInline,), {'model': model_class, 'extra': 0})


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['title', 'slug', 'active']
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
    list_display = ['code', 'vendor', 'discount', 'active', 'date']
    list_filter = ['active']
    search_fields = ['code', 'vendor__name']


@admin.register(Tax)
class TaxAdmin(admin.ModelAdmin):
    list_display = ['country', 'rate', 'active']
    list_editable = ['rate', 'active']
