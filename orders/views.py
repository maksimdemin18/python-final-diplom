
from django.db import transaction
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from notifications.tasks import send_email

from .models import Contact, Order, OrderItem
from .serializers import (
    BasketItemUpdateSerializer,
    BasketItemWriteSerializer,
    BasketSerializer,
    ContactSerializer,
    OrderConfirmSerializer,
    OrderDetailSerializer,
    OrderListSerializer,
    OrderStatusSerializer,
)
from .services import build_admin_order_email, build_user_order_email, get_or_create_basket


class ContactViewSet(viewsets.ModelViewSet):
    serializer_class = ContactSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Contact.objects.filter(user=self.request.user)


class BasketViewSet(viewsets.GenericViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def list(self, request, *args, **kwargs):
        basket = get_or_create_basket(request.user)
        serializer = BasketSerializer(basket)
        return Response(serializer.data)

    def create(self, request, *args, **kwargs):
        basket = get_or_create_basket(request.user)
        serializer = BasketItemWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product_info = serializer.validated_data['product_info']
        quantity = serializer.validated_data['quantity']
        order_item, created = OrderItem.objects.get_or_create(
            order=basket,
            product_info=product_info,
            defaults={'quantity': quantity},
        )
        if not created:
            new_quantity = order_item.quantity + quantity
            if product_info.quantity < new_quantity:
                return Response({'detail': 'Недостаточно товара на складе магазина.'}, status=status.HTTP_400_BAD_REQUEST)
            order_item.quantity = new_quantity
            order_item.save(update_fields=['quantity'])
        return Response(BasketSerializer(basket).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None, *args, **kwargs):
        basket = get_or_create_basket(request.user)
        try:
            order_item = basket.items.select_related('product_info').get(pk=pk)
        except OrderItem.DoesNotExist:
            return Response({'detail': 'Позиция корзины не найдена.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = BasketItemUpdateSerializer(data=request.data, context={'order_item': order_item})
        serializer.is_valid(raise_exception=True)
        order_item.quantity = serializer.validated_data['quantity']
        order_item.save(update_fields=['quantity'])
        return Response(BasketSerializer(basket).data)

    def destroy(self, request, pk=None, *args, **kwargs):
        basket = get_or_create_basket(request.user)
        deleted, _ = basket.items.filter(pk=pk).delete()
        if not deleted:
            return Response({'detail': 'Позиция корзины не найдена.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = (
            Order.objects.exclude(state=Order.State.BASKET)
            .select_related('user', 'contact')
            .prefetch_related('items__product_info__product', 'items__product_info__shop')
        )
        if self.request.user.is_staff:
            return queryset
        return queryset.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action in {'retrieve', 'status'}:
            return OrderDetailSerializer
        return OrderListSerializer

    @action(detail=False, methods=['post'], url_path='confirm')
    @transaction.atomic
    def confirm(self, request, *args, **kwargs):
        serializer = OrderConfirmSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)

        basket = serializer.validated_data['basket']
        if not basket.items.exists():
            return Response({'detail': 'Корзина пуста.'}, status=status.HTTP_400_BAD_REQUEST)

        basket.contact = serializer.validated_data['contact']
        basket.state = Order.State.NEW
        basket.save(update_fields=['contact', 'state', 'updated_at'])

        user_subject, user_message = build_user_order_email(basket)
        admin_subject, admin_message, admin_recipients = build_admin_order_email(basket)
        send_email.delay(subject=user_subject, message=user_message, recipient_list=[request.user.email])
        send_email.delay(subject=admin_subject, message=admin_message, recipient_list=admin_recipients)

        data = OrderDetailSerializer(basket).data
        return Response(data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['patch'], url_path='status', permission_classes=[permissions.IsAdminUser])
    def status(self, request, pk=None, *args, **kwargs):
        order = self.get_object()
        serializer = OrderStatusSerializer(order, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        subject = f'Статус заказа №{order.id} изменён'
        message = f'Новый статус вашего заказа: {order.get_state_display()}'
        send_email.delay(subject=subject, message=message, recipient_list=[order.user.email])

        return Response(OrderDetailSerializer(order).data)
