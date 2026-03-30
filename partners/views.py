
from django.http import HttpResponse
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from orders.models import Order
from orders.serializers import PartnerOrderSerializer

from .models import Shop
from .permissions import IsShopUser
from .serializers import ImportCatalogSerializer, ShopStateSerializer
from .services import export_catalog_to_payload, render_catalog_yaml
from .tasks import do_export, do_import


class PartnerViewSet(viewsets.GenericViewSet):
    permission_classes = [permissions.IsAuthenticated, IsShopUser]
    parser_classes = [JSONParser, FormParser, MultiPartParser]

    def get_shop(self) -> Shop:
        shop, _ = Shop.objects.get_or_create(
            user=self.request.user,
            defaults={'name': self.request.user.company or self.request.user.email},
        )
        return shop

    @action(detail=False, methods=['get', 'post'], url_path='state')
    def state(self, request, *args, **kwargs):
        shop = self.get_shop()
        if request.method == 'GET':
            serializer = ShopStateSerializer(shop)
            return Response(serializer.data)

        serializer = ShopStateSerializer(shop, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @action(detail=False, methods=['post'], url_path='import')
    def import_catalog(self, request, *args, **kwargs):
        shop = self.get_shop()
        serializer = ImportCatalogSerializer(data=request.data, context={'shop': shop})
        serializer.is_valid(raise_exception=True)

        uploaded_file = serializer.validated_data.get('file')
        url = serializer.validated_data.get('url', '')
        filename = serializer.validated_data.get('filename', '')

        if url:
            shop.url = url
        if filename:
            shop.filename = filename
        if url or filename:
            shop.save(update_fields=['url', 'filename', 'updated_at'])

        if uploaded_file:
            yaml_text = uploaded_file.read().decode('utf-8')
            task = do_import.delay(shop.id, yaml_text=yaml_text)
        else:
            task = do_import.delay(shop.id, url=url, filename=filename)

        return Response({'detail': 'Импорт запущен.', 'task_id': task.id}, status=status.HTTP_202_ACCEPTED)

    @action(detail=False, methods=['get'], url_path='export')
    def export_catalog(self, request, *args, **kwargs):
        shop = self.get_shop()
        payload = export_catalog_to_payload(shop)
        yaml_text = render_catalog_yaml(payload)
        response = HttpResponse(yaml_text, content_type='application/x-yaml; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="shop_{shop.id}_catalog.yaml"'
        return response

    @action(detail=False, methods=['post'], url_path='export-task')
    def export_catalog_task(self, request, *args, **kwargs):
        shop = self.get_shop()
        task = do_export.delay(shop.id)
        return Response({'detail': 'Экспорт запущен.', 'task_id': task.id}, status=status.HTTP_202_ACCEPTED)

    @action(detail=False, methods=['get'], url_path='orders')
    def orders(self, request, *args, **kwargs):
        shop = self.get_shop()
        queryset = (
            Order.objects.filter(items__product_info__shop=shop)
            .exclude(state=Order.State.BASKET)
            .select_related('user', 'contact')
            .prefetch_related('items__product_info__product', 'items__product_info__shop')
            .distinct()
            .order_by('-created_at')
        )
        serializer = PartnerOrderSerializer(queryset, many=True, context={'request': request, 'shop': shop})
        return Response(serializer.data)
