
import django_filters
from rest_framework import permissions, viewsets

from .models import Category, ProductInfo
from .serializers import CategorySerializer, ProductDetailSerializer, ProductListSerializer


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.prefetch_related('shops').all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class ProductInfoFilter(django_filters.FilterSet):
    category = django_filters.NumberFilter(field_name='product__category_id')
    shop = django_filters.NumberFilter(field_name='shop_id')

    class Meta:
        model = ProductInfo
        fields = ('category', 'shop')


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [permissions.AllowAny]
    filterset_class = ProductInfoFilter
    search_fields = ('product__name', 'product__description', 'shop__name', 'model')
    ordering_fields = ('price', 'quantity', 'product__name')

    def get_queryset(self):
        return ProductInfo.objects.select_related(
            'product',
            'product__category',
            'shop',
        ).prefetch_related('parameters__parameter')

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ProductDetailSerializer
        return ProductListSerializer
