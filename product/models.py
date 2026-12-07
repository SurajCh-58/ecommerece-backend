from django.db import models
from django.core.exceptions import ValidationError
from product.helpers import generate_uniqueslug

class Category(models.Model):
    name=models.CharField(max_length=100)
    slug=models.SlugField(max_length=100,unique=True,blank=True)

    def save(self,*args,**kwargs):
        if not self.slug:
            self.slug=generate_uniqueslug(self,self.name)
        super().save(*args,**kwargs)


    def __str__(self):
        return self.name

class Product(models.Model):
    name=models.CharField(max_length=100)
    price=models.DecimalField(max_digits=10,decimal_places=2)
    slug=models.SlugField(max_length=120,unique=True,blank=True)
    category=models.ForeignKey(Category,on_delete=models.CASCADE,related_name='products')
    stock=models.PositiveIntegerField()
    is_active=models.BooleanField(default=False)
    description=models.TextField(blank=True,null=True)

    def save(self,*args,**kwargs):
        if not self.slug:
            self.slug=generate_uniqueslug(self,self.name)
        super().save(*args,**kwargs)

    def __str__(self):
        return self.name

class ProductImage(models.Model):
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name='images')
    image=models.ImageField(upload_to='products/')
    is_featured=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints=[
            models.UniqueConstraint
            (
                fields=['product'],
                condition=models.Q(is_featured=True),
                name='Only one featured image per product.'
            )
        ]

    def clean(self):
        if self.product_id:
            existing_images = ProductImage.objects.filter(
                product=self.product
            )

            if self.pk:
                existing_images = existing_images.exclude(pk=self.pk)

            if existing_images.count() >= 5:
                raise ValidationError(
                    "A product cannot have more than 5 images."
                )

    def __str__(self):
        return f"{self.product.name} - Image {self.id}"