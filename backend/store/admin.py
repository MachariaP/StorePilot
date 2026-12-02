from django.contrib import admin

from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['title', 'slug', 'active']
    search_fields = ['title']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['title', 'vendor', 'category', 'price', 'stock_qty', 'in_stock', 'status', 'featured']
    list_filter = ['status', 'featured', 'in_stock', 'category']
    search_fields = ['title', 'pid', 'vendor__name']
