
from django.contrib import admin
from unfold.admin import ModelAdmin,TabularInline
from .models import Category, Product, ProductImage


@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = ('id', 'name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


class ProductImageInline(TabularInline):
    model = ProductImage
    extra = 1
    max_num = 5
    fields = ('image', 'is_featured')
    

@admin.register(Product)
class ProductAdmin(ModelAdmin):
    list_display = (
        'id',
        'name',
        'price',
        'category',
        'stock',
        'is_active',
    )

    list_filter = ('category', 'is_active')
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}

    inlines = [ProductImageInline]
