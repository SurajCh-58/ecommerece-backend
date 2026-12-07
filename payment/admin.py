from django.contrib import admin
from unfold.admin import ModelAdmin

from payment.models import Payment


@admin.register(Payment)
class PaymentAdmin(ModelAdmin):
    list_display = ['id', 'order','payment_method','amount', 'payment_status',  'created_at']
    list_filter = ['payment_status']
    readonly_fields = ['verified_at', 'created_at', 'updated_at']
    list_display_links=['status']
