from django.db import models
from decimal import Decimal
from account.models import User
from product.models import Product
# Create your models here.

class Order(models.Model):
    class PaymentStatus(models.TextChoices):
        PENDING='pending','Pending'
        PAID='paid','Paid'
        FAILED='failed','Failed'
        REFUNDED='refunded','Refunded'
    class OrderStatus(models.TextChoices):
        PENDING='pending','Pending'
        CONFIRMED='confirmed','Confirmed'
        SHIPPED='shipped','Shipped'
        DELIVERED='delivered','Delivered'
        CANCELLED='cancelled','Cancelled'

    user=models.ForeignKey(User,on_delete=models.PROTECT,related_name='orders')
    shipping_name=models.CharField(max_length=100)
    shipping_address=models.CharField(max_length=100)
    shipping_contact=models.CharField(max_length=20)

    payment_status=models.CharField(max_length=20,choices=PaymentStatus.choices,default=PaymentStatus.PENDING)
    order_status=models.CharField(max_length=20,choices=OrderStatus.choices,default=OrderStatus.PENDING)
    total_amount=models.DecimalField(max_digits=10,decimal_places=2)

    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)


    def __str__(self):
        return f"Order # {self.pk} - {self.user}"

class OrderItem(models.Model):
    order=models.ForeignKey(Order,on_delete=models.PROTECT,related_name='items')
    product=models.ForeignKey(Product,on_delete=models.PROTECT,related_name='order_product')
    product_name=models.CharField(max_length=100)
    price=models.DecimalField(max_digits=10,decimal_places=2)
    quantity=models.PositiveIntegerField()
    sub_total=models.DecimalField(max_digits=10,decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product_name}"



    