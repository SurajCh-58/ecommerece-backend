from django.db import models
from order.models import Order
from account.models import User

# Create your models here.
class Payment(models.Model):
    class PaymentStatus(models.TextChoices):
        PENDING='pending','Pending'
        COMPLETED='completed','Completed'
        FAILED='failed','Failed'
        CANCELLED='cancelled','Cancelled'
        REFUNDED='refunded','Refunded'

    class PaymentMethod(models.TextChoices):
        ESEWA='esewa','Esewa'
        KHALTI='khalti','Khalti'
    order=models.ForeignKey(Order,on_delete=models.PROTECT,related_name='payments')
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='user_payments')
    payment_method=models.CharField(max_length=20,choices=PaymentMethod.choices)
    amount=models.DecimalField(max_digits=10,decimal_places=2)
    payment_status=models.CharField(max_length=20,choices=PaymentStatus.choices,default=PaymentStatus.PENDING)
    verified_at=models.DateTimeField(null=True,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Payment # {self.pk} - {self.payment_status}"

