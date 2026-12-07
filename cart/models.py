from django.db import models
from account.models import User
from product.models import Product
from decimal import Decimal

# Create your models here.
class Cart(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name='cart')
    created_at=models.DateTimeField(auto_now_add=True)

    @property
    def total(self):
        return sum((item.sub_total for item in self.items.all()),Decimal(0))

    def __str__(self):
        return f"{self.user.username}' cart"

class CartItem(models.Model):
    cart=models.ForeignKey(Cart,on_delete=models.CASCADE,related_name='items')
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name='products')
    quantity=models.PositiveIntegerField()
    created_at=models.DateTimeField(auto_now_add=True)

    @property
    def sub_total(self):
        return self.product.price*self.quantity

    class Meta:
        constraints=[
            models.UniqueConstraint(
                fields=['product','cart'],
                name="unique product per cart"
            )
        ]
