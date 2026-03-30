from decimal import Decimal

from django.conf import settings
from django.db import transaction

from .models import Order


@transaction.atomic
def get_or_create_basket(user):
    basket, _ = Order.objects.get_or_create(user=user, state=Order.State.BASKET)
    return basket


def calculate_order_total(order: Order) -> Decimal:
    return sum((item.product_info.price * item.quantity for item in order.items.all()), Decimal('0.00'))


def build_user_order_email(order: Order) -> tuple[str, str]:
    lines = [
        f'Заказ №{order.id} сохранён со статусом "{order.get_state_display()}".',
        '',
        'Состав заказа:',
    ]
    for item in order.items.select_related('product_info__product', 'product_info__shop'):
        lines.append(
            f'- {item.product_info.product.name} / {item.product_info.shop.name} / '
            f'{item.quantity} шт. / {item.product_info.price} ₽'
        )
    lines.extend([
        '',
        f'Итого: {calculate_order_total(order)} ₽',
    ])
    return 'Подтверждение заказа', '\n'.join(lines)


def build_admin_order_email(order: Order) -> tuple[str, str, list[str]]:
    subject = f'Новый заказ №{order.id}'
    lines = [
        f'Пользователь: {order.user.email}',
        f'Контакт: {order.contact}',
        '',
        'Позиции:',
    ]
    for item in order.items.select_related('product_info__product', 'product_info__shop'):
        lines.append(
            f'- {item.product_info.product.name} / {item.product_info.shop.name} / '
            f'{item.quantity} шт. / {item.product_info.price} ₽'
        )
    lines.extend([
        '',
        f'Итого: {calculate_order_total(order)} ₽',
    ])
    return subject, '\n'.join(lines), [settings.ORDER_ADMIN_EMAIL]
