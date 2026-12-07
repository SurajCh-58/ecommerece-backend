from django.shortcuts import render
from cart.serializers import CartSerializer,CartItemUpdateSerializer,CartItemCreateSerializer
from rest_framework.generics import RetrieveAPIView,RetrieveUpdateAPIView,CreateAPIView,DestroyAPIView
from rest_framework.permissions import IsAuthenticated
from cart.models import Cart,CartItem
# Create your views here.

class CartView(RetrieveAPIView):
    serializer_class=CartSerializer
    permission_classes=[IsAuthenticated]

    def get_object(self):
        cart,_=Cart.objects.get_or_create(user=self.request.user)
        return Cart.objects.prefetch_related('items__product__images').get(id=cart.id)

class CartCreateView(CreateAPIView):
    serializer_class=CartItemCreateSerializer
    permission_classes=[IsAuthenticated]

class CartItemUpdateView(RetrieveUpdateAPIView):
    serializer_class=CartItemUpdateSerializer
    permission_classes=[IsAuthenticated]

    def get_queryset(self):
        return CartItem.objects.filter(cart__user=self.request.user).select_related('cart','product')

class CartItemDeleteView(DestroyAPIView):
    permission_classes=[IsAuthenticated]
    def get_queryset(self):
        return CartItem.objects.filter(cart__user=self.request.user).select_related('cart')