from django.contrib import admin

from .models import Vendor


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'mobile', 'active', 'date']
    list_filter = ['active', 'date']
    search_fields = ['name', 'user__email']
