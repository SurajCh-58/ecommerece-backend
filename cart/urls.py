from django.urls import path
from cart.views import CartView,CartCreateView,CartItemUpdateView,CartItemDeleteView

urlpatterns = [
    path('all/',CartView.as_view(),name='cart'),
    path('create/',CartCreateView.as_view(),name='caritem-create'),
    path('<int:pk>/update/',CartItemUpdateView.as_view(),name='cartitem-update'),
    path('<int:pk>/delete/',CartItemDeleteView.as_view(),name='cartitem-delete')
]
