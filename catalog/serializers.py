
from rest_framework import serializers

from .models import Category, ProductInfo, ProductParameter


class CategorySerializer(serializers.ModelSerializer):
    shops = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ('id', 'name', 'shops')

    def get_shops(self, obj):
        return [shop.name for shop in obj.shops.all()]


class ProductParameterSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='parameter.name', read_only=True)

    class Meta:
        model = ProductParameter
        fields = ('name', 'value')


class ProductListSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='product.name', read_only=True)
    description = serializers.CharField(source='product.description', read_only=True)
    shop = serializers.CharField(source='shop.name', read_only=True)
    parameters = ProductParameterSerializer(many=True, read_only=True)

    class Meta:
        model = ProductInfo
        fields = ('id', 'name', 'description', 'shop', 'parameters', 'price', 'quantity')


class ProductDetailSerializer(serializers.ModelSerializer):
    name = serializers.CharField(source='product.name', read_only=True)
    description = serializers.CharField(source='product.description', read_only=True)
    shop = serializers.CharField(source='shop.name', read_only=True)
    category = serializers.CharField(source='product.category.name', read_only=True)
    parameters = ProductParameterSerializer(many=True, read_only=True)

    class Meta:
        model = ProductInfo
        fields = ('id', 'name', 'description', 'shop', 'category', 'model', 'parameters', 'price', 'price_rrc', 'quantity')
