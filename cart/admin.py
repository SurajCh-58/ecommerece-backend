from django.contrib import admin
from unfold.admin import ModelAdmin
from cart.models import Cart,CartItem
# Register your models here.

@admin.register(Cart)
class CartAdmin(ModelAdmin):
    list_display=['user','created_at']

@admin.register(CartItem)
class CartItemAdmin(ModelAdmin):
    list_display=['cart','product','quantity','created_at']