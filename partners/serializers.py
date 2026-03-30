
from rest_framework import serializers

from .models import Shop


class ShopStateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shop
        fields = ('id', 'name', 'url', 'filename', 'state')
        read_only_fields = ('id',)


class ImportCatalogSerializer(serializers.Serializer):
    file = serializers.FileField(required=False)
    url = serializers.URLField(required=False, allow_blank=False)
    filename = serializers.CharField(required=False, allow_blank=False)

    def validate(self, attrs):
        if attrs.get('file') or attrs.get('url') or attrs.get('filename'):
            return attrs
        shop = self.context['shop']
        if not shop.url and not shop.filename:
            raise serializers.ValidationError('Передайте file, url или filename, либо задайте url/filename у магазина.')
        return attrs
