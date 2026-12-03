from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from . import admin_security
from .models import Profile, User

admin.site.has_permission = admin_security.has_permission  # staff, and past the second step


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['full_name', 'email', 'username', 'phone']
    search_fields = ['full_name', 'email', 'username']
    list_filter = ['date_joined', 'is_staff', 'is_active']
    fieldsets = BaseUserAdmin.fieldsets + (('Contact', {'fields': ('full_name', 'phone')}),)
    add_fieldsets = (
        (None, {'classes': ('wide',), 'fields': ('email', 'username', 'password1', 'password2')}),
    )


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'user', 'gender', 'country']
    list_editable = ['gender', 'country']
    search_fields = ['full_name', 'user__email']
    list_filter = ['date']
