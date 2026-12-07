from product.serializers import CategorySerializer,ProductSerializer
from rest_framework.generics import ListAPIView,RetrieveAPIView
from rest_framework.permissions import IsAuthenticated,AllowAny
from product.models import Category,Product
# Create your views here.

class CategoryListView(ListAPIView):
    serializer_class=CategorySerializer
    permission_classes=[AllowAny]

    def get_queryset(self):
        return Category.objects.all()

class ProductListView(ListAPIView):
    serializer_class=ProductSerializer
    permission_classes=[AllowAny]

    def get_queryset(self):
        queryset=Product.objects.filter(is_active=True).select_related('category').prefetch_related('images')
        slug=self.request.query_params.get('category')
        if slug:
            queryset=queryset.filter(category__slug=slug)
        sort=self.request.query_params.get('sort')
        if sort == 'low to high':
            queryset=queryset.order_by('price')
        if sort == 'high to low':
            queryset=queryset.order_by('-price')
        return queryset
    
class CategoryProductView(ListAPIView):
    serializer_class=ProductSerializer
    permission_classes=[AllowAny]

    def get_queryset(self):
        queryset=Product.objects.filter(category__slug=self.request.kwargs.get('slug'),is_active=True)
        sort=self.request.query_params.get('sort')
        if sort == 'low to high':
            queryset=Product.objects.filter('price')
        if sort == 'high to low':
            queryset=Product.objects.filter('-price')
        return queryset

class ProductDetailView(RetrieveAPIView):
    serializer_class=ProductSerializer
    permission_classes=[AllowAny]
    lookup_field='slug'

    def get_queryset(self):
        return Product.objects.filter(is_active=True).prefetch_related('images')