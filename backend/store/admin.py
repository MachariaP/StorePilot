from django.contrib import admin

from .models import Category, Color, Gallery, Product, Size, Specification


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
