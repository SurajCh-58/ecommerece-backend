from order.serializers import OrderItemSerializer,OrderListSerializer,OrderSerializer
from rest_framework.generics import CreateAPIView,ListAPIView,RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError
from rest_framework import status
from rest_framework.response import Response
from django.db import transaction
from django.core.exceptions import ObjectDoesNotExist
from cart.models import Cart
from order.models import Order,OrderItem
from decimal import Decimal
# Create your views here.

class OrderCreateView(CreateAPIView):
    serializer_class=OrderSerializer
    permission_classes=[IsAuthenticated]

    @transaction.atomic
    def create(self,request,*args,**kwargs):
        user=self.request.user
        serilaizer=self.get_serializer(data=request.data)
        serilaizer.is_valid(raise_exception=True)

        try:
         profile=user.profile
        except ObjectDoesNotExist:
            raise ValidationError({'profile':"profile doesn't exist."})
        if not user.full_name:
            raise ValidationError({'full_name':'please add your full name.'})

        if not profile.address or not profile.contact:
            raise ValidationError({'profile':'please complete your profile.'})
        
        cart=Cart.objects.filter(user=user).first()

        if not cart:
            raise ValidationError({'cart':"cart doesn't exist."})
        total_amount=Decimal('0.00')
        order=Order.objects.create(
            user=user,
            shipping_name=user.full_name,
            shipping_address=profile.address,
            shipping_contact=profile.contact,
            total_amount=total_amount
        )

        cart_items=cart.items.all()
        if not cart_items:
            raise ValidationError({'cart_item':'your cart is empty.'})
        for cart_item in cart_items:
            product=cart_item.product
            sub_total=cart_item.quantity*product.price

            if not product.is_active:
                raise ValidationError({'product':'product is not available.'})
            if cart_item.quantity > product.stock:
                raise ValidationError({'stock':f"Only {product.stock} is available in stock"})
            item=OrderItem.objects.create(
                order=order,
                product=product,
                price=product.price,
                quantity=cart_item.quantity,
                sub_total=sub_total
            )
            product.stock-=cart_item.quantity
            product.save(update_fields=['stock'])
            total_amount+=sub_total

        order.total_amount=total_amount
        order.save(update_fields=['total_amount'])
        cart.items.all().delete()

        data=OrderSerializer(order).data
        return Response(data,status=status.HTTP_201_CREATED)

class OrderListView(ListAPIView):
    serializer_class=OrderListSerializer
    permission_classes=[IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)

class OrderReteriveView(RetrieveAPIView):
    serializer_class=OrderSerializer
    permission_classes=[IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)
