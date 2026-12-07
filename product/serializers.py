from rest_framework import serializers
from product.models import Product,Category,ProductImage

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model=Category
        fields=['id','name','slug']


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model=ProductImage
        fields=['id','image','is_featured']

class ProductSerializer(serializers.ModelSerializer):
    images=ProductImageSerializer(many=True,read_only=True)
    category=CategorySerializer(read_only=True)
    stockstatus=serializers.SerializerMethodField()
    featured_image=serializers.SerializerMethodField()
    class Meta:
        model=Product
        fields=['id','name','price','category',
                'stock','is_active','description','stockstatus',
                'featured_image','images']

    def get_stockstatus(self,obj):
        return "Out of Stock" if obj.stock==0 else "In Stock"

    def get_featured_image(self,obj):
        featured=next(
            (image for image in obj.images.all() if image.is_featured),None)

        if featured:
            return ProductImageSerializer(featured,context=self.context).data
        return None
