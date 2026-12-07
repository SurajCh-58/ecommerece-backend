from django.utils.text import slugify

def generate_uniqueslug(instance,value):
    slug=slugify(value)
    base_slug=slug
    count=1
    model=instance.__class__
    while model.objects.filter(slug=slug).exclude(pk=instance.pk).exists():
        slug=f"{base_slug}-{count}"
        count+=1
    return slug