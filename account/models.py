from django.db import models
from django.contrib.auth.models import BaseUserManager,AbstractUser

# Create your models here.

class CustomUserManager(BaseUserManager):

    def create_user(self,username,password=None,**extra_fields):
        if not username:
            raise ValueError("username needed")
        if extra_fields.get('full_name') is None:
            raise ValueError("please enter full name.")
        if extra_fields.get('email') is None:
            raise ValueError("please enter email address.")

        Model=self.model
        user=Model.objects.create(username=username,**extra_fields)
        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self,username,password=None,**extra_fields):
        extra_fields.setdefault('is_staff',True)
        extra_fields.setdefault('is_superuser',True)
        extra_fields.setdefault('is_active',True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('is_staff must be set True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('is_superuser must be set True')

        return self.create_user(username,password,**extra_fields)

class User(AbstractUser):
    first_name=None
    last_name=None
    USERNAME_FIELD='username'
    full_name=models.CharField(max_length=100,blank=True)
    email=models.EmailField(unique=True)
    REQUIRED_FIELDS=['full_name','email']

    objects=CustomUserManager()

class Profile(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE,related_name="profile")
    profile_image=models.ImageField(upload_to="profile_images/",blank=True,null=True)
    address=models.TextField(blank=True,null=True)
    contact=models.CharField(max_length=20)

    def __str__(self):
        return self.user.username