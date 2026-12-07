from rest_framework import serializers
from order.models import Order,OrderItem

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model=OrderItem
        fields=['id','product','product_name','price','quantity','sub_total']
        read_only_fields=fields

class OrderListSerializer(serializers.ModelSerializer):
    item_count=serializers.SerializerMethodField
    product_name=serializers.CharField(source='orderitem.product_name',read_only=True)
    product_quantity=serializers.IntegerField(source='orderitem.quantity',read_only=True)
    class Meta:
        model=Order
        fields=['id','product_name','product_quantity','order_status','payment_status','total_amount','created_at']

class OrderSerializer(serializers.ModelSerializer):
    items=OrderItemSerializer
    class Meta:
        model=Order
        fields=[
            'id',
            'shipping_name',
            'shipping_address',
            'shipping_contact',
            'payment_status',
            'order_status',
            'total_amount',
            'items',
            'created_at',
            'updated_at'
        ]
        read_only_fields=fields