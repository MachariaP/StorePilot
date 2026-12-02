from django.contrib import admin, messages
from rest_framework.exceptions import APIException

from .models import Payout, Vendor
from .payouts import create_payout, mark_sent, ready, total


def run(modeladmin, request, queryset, work, done):
    for item in queryset:
        try:
            work(item)
            modeladmin.message_user(request, f'{item}: {done}')
        except APIException as error:
            modeladmin.message_user(request, f'{item}: {error.detail}', messages.ERROR)


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'user', 'verified_phone', 'active', 'ready_to_pay', 'date']
    list_display_links = ['code', 'name']
    readonly_fields = ['code']
    list_editable = ['active']  # approve shops from the list
    list_filter = ['active', 'date']
    search_fields = ['code', 'name', 'user__email', 'verified_phone', 'mobile']
    actions = ['make_payouts']

    @admin.display(description='Ready to pay')
    def ready_to_pay(self, vendor):
        return f'KSh {total(ready(vendor))}'

    @admin.action(description='Create a payout for delivered sales', permissions=['change'])
    def make_payouts(self, request, queryset):
        run(self, request, queryset, create_payout, 'payout created; send the money, then record it under Payouts')


@admin.register(Payout)
class PayoutAdmin(admin.ModelAdmin):
    list_display = ['vendor', 'amount', 'status', 'reference', 'date']
    list_filter = ['status']
    readonly_fields = ['vendor', 'amount', 'status', 'paid_date']
    actions = ['sent']

    def has_add_permission(self, request):
        return False  # created from the vendor list, so the amount is always worked out

    def has_delete_permission(self, request, obj=None):
        return False  # a financial record

    @admin.action(description='Record as sent (reference saved)', permissions=['change'])
    def sent(self, request, queryset):
        run(self, request, queryset, mark_sent, 'recorded as sent')
