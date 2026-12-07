from django.urls import path
from product.views import ProductListView,ProductDetailView,CategoryListView,CategoryProductView

urlpatterns = [
    path('products/',ProductListView.as_view(),name='all-products'),
    path('categories/',CategoryListView.as_view(),name='all-categories'),
    path('<slug:slug>/',ProductDetailView.as_view(),name='product'),
    path('category/<slug:slug>/',CategoryProductView.as_view(),name='category-product')
]
