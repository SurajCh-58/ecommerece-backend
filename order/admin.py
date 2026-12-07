from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline

from order.models import Order, OrderItem


class OrderItemInline(TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'product_name', 'price', 'quantity', 'sub_total']
    can_delete = False


@admin.register(Order)
class OrderAdmin(ModelAdmin):
    list_display = ['id', 'user', 'payment_status', 'order_status', 'total_amount', 'created_at']
    list_filter = ['payment_status', 'order_status']
    search_fields = ['user__username', 'user__email', 'shipping_name']
    inlines = [OrderItemInline]
    list_display_links=['user']

@admin.register(OrderItem)
class OrderItemAdmin(ModelAdmin):
    list_display = ['id', 'order', 'product', 'quantity', 'price']
    search_fields = ['product__name']