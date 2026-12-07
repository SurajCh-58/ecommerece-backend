from django.urls import path
from order.views import OrderCreateView,OrderListView,OrderReteriveView
urlpatterns = [
    path('create/',OrderCreateView.as_view(),name='create-order'),
    path('list/',OrderListView.as_view(),name='order-history'),
    path('<int:pk>/',OrderReteriveView.as_view(),name='order')
]
