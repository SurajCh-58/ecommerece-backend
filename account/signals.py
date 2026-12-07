from django.dispatch import receiver
from django.db.models.signals import post_save
from account.models import User,Profile

@receiver(post_save,sender=User)
def profile_create(sender,instance,created,**kwargs):
    if created:
        Profile.objects.create(user=instance)