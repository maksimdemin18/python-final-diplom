
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Contact(models.Model):
    class Type(models.TextChoices):
        PHONE = 'phone', 'Телефон'
        ADDRESS = 'address', 'Адрес'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='contacts')
    type = models.CharField('Тип контакта', max_length=20, choices=Type.choices)
    value = models.JSONField('Значение')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Контакт пользователя'
        verbose_name_plural = 'Контакты пользователей'

    def clean(self):
        existing = Contact.objects.filter(user=self.user, type=self.type)
        if self.pk:
            existing = existing.exclude(pk=self.pk)
        if self.type == self.Type.PHONE and existing.exists():
            raise ValidationError('У пользователя может быть только один телефон.')
        if self.type == self.Type.ADDRESS and existing.count() >= 5:
            raise ValidationError('У пользователя может быть не более пяти адресов.')

    @property
    def phone(self) -> str:
        return self.value.get('phone', '')

    def __str__(self) -> str:
        if self.type == self.Type.PHONE:
            return self.phone or 'Телефон'
        city = self.value.get('city', '')
        street = self.value.get('street', '')
        house = self.value.get('house', '')
        return ', '.join(part for part in [city, street, house] if part)


class Order(models.Model):
    class State(models.TextChoices):
        BASKET = 'basket', 'Корзина'
        NEW = 'new', 'Новый'
        CONFIRMED = 'confirmed', 'Подтверждён'
        ASSEMBLED = 'assembled', 'Собран'
        SENT = 'sent', 'Отправлен'
        DELIVERED = 'delivered', 'Доставлен'
        CANCELED = 'canceled', 'Отменён'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='orders')
    contact = models.ForeignKey(Contact, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    state = models.CharField('Статус', max_length=20, choices=State.choices, default=State.BASKET)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f'Order #{self.pk} ({self.user.email})'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product_info = models.ForeignKey('catalog.ProductInfo', on_delete=models.CASCADE, related_name='order_items')
    quantity = models.PositiveIntegerField('Количество', default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=('order', 'product_info'), name='unique_product_info_in_order'),
        ]

    def __str__(self) -> str:
        return f'{self.product_info} x {self.quantity}'
