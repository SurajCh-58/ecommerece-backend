from django.urls import path
from payment.views import PaymentView

urlpatterns = [
    path('complete/',PaymentView.as_view(),name='payments')
]
