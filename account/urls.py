from django.urls import path
from account.views import UserDashboardView

urlpatterns = [
    path('dashboard',UserDashboardView.as_view(),name='dashboard')
]