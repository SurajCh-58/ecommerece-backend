from rest_framework import serializers
from cart.models import Cart,CartItem
from rest_framework.exceptions import ValidationError

class CartItemSerializer(serializers.ModelSerializer):
    product_name=serializers.CharField(source="product.name",read_only=True)
    product_price=serializers.CharField(source="product.price",read_only=True)
    product_image=serializers.SerializerMethodField()
    class Meta:
        model=CartItem
        fields=['id','product','product_name','product_price','product_image','quantity','sub_total']

    def get_product_image(self,obj):
        featured_image=next((image for image in obj.product.images.all() 
                            if image.is_featured),None)
        if featured_image:
            return featured_image.image.url
        return None
class CartItemCreateSerializer(serializers.ModelSerializer):
    product_name=serializers.CharField(source="product.name",read_only=True)
    product_price=serializers.CharField(source="product.name",read_only=True)

    class Meta:
        model=CartItem
        fields=['id','product','product_name','product_price','quantity','sub_total']
        read_only_fields=['id']

    def validate(self,attrs):
        product=attrs['product']
        quantity=attrs['quantity']

        if not product.is_active:
            raise ValidationError({'product':'This product is not available.'})
        user=self.context['request'].user
        existing=CartItem.objects.filter(cart__user=user,product=product).select_related('product').first()
        if existing:
            quantity=quantity+existing.quantity
        if quantity>product.stock:
            raise ValidationError({'quantity':f'Only {product.stock} is available in stock.'})
        return attrs

    def create(self,validated_data):
        product=validated_data['product']
        quantity=validated_data['quantity']

        user=self.context['request'].user

        cart,_=Cart.objects.get_or_create(user=user)

        item,created=CartItem.objects.get_or_create(cart=cart,
                                                product=product,
                                                defaults={'quantity':quantity})
        if not created:
            item.quantity = (item.quantity or 0) + quantity
            item.save(update_fields=['quantity'])
        return item

    def to_representation(self, instance):
        return CartItemSerializer(instance,context=self.context).data

class CartItemUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model=CartItem
        fields=['quantity']

    def validate_quantity(self,quantity):
        product=self.instance.product

        if quantity > product.stock:
            raise ValidationError({'quantity' : f'Only {product.stock} is available in stock.'})
        return quantity                               

    def to_representation(self, instance):
        return CartItemSerializer(instance,context=self.context).data

class CartSerializer(serializers.ModelSerializer):
    items=CartItemSerializer(many=True,read_only=True)

    class Meta:
        model=Cart
        fields=['id','items','total']