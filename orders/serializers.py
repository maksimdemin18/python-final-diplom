
from decimal import Decimal

from rest_framework import serializers

from catalog.models import ProductInfo

from .models import Contact, Order, OrderItem


class ContactSerializer(serializers.ModelSerializer):
    last_name = serializers.CharField(required=False, allow_blank=True)
    first_name = serializers.CharField(required=False, allow_blank=True)
    middle_name = serializers.CharField(required=False, allow_blank=True)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.CharField(required=False, allow_blank=True)
    address = serializers.CharField(required=False, allow_blank=True)
    city = serializers.CharField(required=False, allow_blank=True)
    street = serializers.CharField(required=False, allow_blank=True)
    house = serializers.CharField(required=False, allow_blank=True)
    building = serializers.CharField(required=False, allow_blank=True)
    structure = serializers.CharField(required=False, allow_blank=True)
    apartment = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Contact
        fields = (
            'id',
            'type',
            'last_name',
            'first_name',
            'middle_name',
            'email',
            'phone',
            'address',
            'city',
            'street',
            'house',
            'building',
            'structure',
            'apartment',
            'value',
        )
        read_only_fields = ('id', 'value')

    def to_representation(self, instance):
        data = super().to_representation(instance)
        for key, value in instance.value.items():
            data[key] = value
        return data

    def validate(self, attrs):
        request = self.context['request']
        instance = getattr(self, 'instance', None)
        contact_type = attrs.get('type') or (instance.type if instance else None)
        if instance and 'type' in attrs and attrs['type'] != instance.type:
            raise serializers.ValidationError({'type': 'Изменение типа контакта не поддерживается.'})

        if not contact_type:
            raise serializers.ValidationError({'type': 'Поле type обязательно.'})

        user = request.user
        queryset = Contact.objects.filter(user=user, type=contact_type)
        if instance:
            queryset = queryset.exclude(pk=instance.pk)

        if contact_type == Contact.Type.PHONE:
            if queryset.exists():
                raise serializers.ValidationError({'type': 'Можно хранить только один телефон.'})
            phone = attrs.get('phone') or (instance.value.get('phone') if instance else '')
            if not phone:
                raise serializers.ValidationError({'phone': 'Для телефонного контакта укажите phone.'})
        elif contact_type == Contact.Type.ADDRESS:
            if queryset.count() >= 5:
                raise serializers.ValidationError({'type': 'Можно хранить не более 5 адресов.'})
            required_fields = ('last_name', 'first_name', 'email', 'phone', 'address', 'city', 'street', 'house')
            for field_name in required_fields:
                field_value = attrs.get(field_name)
                if field_value is None and instance:
                    field_value = instance.value.get(field_name)
                if not field_value:
                    raise serializers.ValidationError({field_name: 'Это поле обязательно для адреса.'})
        else:
            raise serializers.ValidationError({'type': 'Неизвестный тип контакта.'})
        return attrs

    def _extract_value(self, validated_data, instance=None):
        contact_type = validated_data.get('type') or (instance.type if instance else None)
        base_value = dict(instance.value) if instance else {}
        allowed_keys = {
            Contact.Type.PHONE: ('phone',),
            Contact.Type.ADDRESS: (
                'last_name',
                'first_name',
                'middle_name',
                'email',
                'phone',
                'address',
                'city',
                'street',
                'house',
                'building',
                'structure',
                'apartment',
            ),
        }[contact_type]
        for key in allowed_keys:
            if key in validated_data:
                base_value[key] = validated_data.pop(key)
        return base_value

    def create(self, validated_data):
        value = self._extract_value(validated_data)
        return Contact.objects.create(user=self.context['request'].user, value=value, **validated_data)

    def update(self, instance, validated_data):
        value = self._extract_value(validated_data, instance=instance)
        instance.value = value
        instance.save(update_fields=['value'])
        return instance


class BasketItemWriteSerializer(serializers.Serializer):
    product_info = serializers.PrimaryKeyRelatedField(queryset=ProductInfo.objects.select_related('shop').all())
    quantity = serializers.IntegerField(min_value=1)

    def validate(self, attrs):
        product_info = attrs['product_info']
        quantity = attrs['quantity']
        if not product_info.shop.state:
            raise serializers.ValidationError('Магазин временно не принимает заказы.')
        if product_info.quantity < quantity:
            raise serializers.ValidationError('Недостаточно товара на складе магазина.')
        return attrs


class BasketItemUpdateSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1)

    def validate_quantity(self, value):
        order_item = self.context['order_item']
        if order_item.product_info.quantity < value:
            raise serializers.ValidationError('Недостаточно товара на складе магазина.')
        return value


class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product_info.product.name', read_only=True)
    shop = serializers.CharField(source='product_info.shop.name', read_only=True)
    model = serializers.CharField(source='product_info.model', read_only=True)
    price = serializers.DecimalField(source='product_info.price', max_digits=10, decimal_places=2, read_only=True)
    line_total = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ('id', 'product_info', 'product_name', 'shop', 'model', 'quantity', 'price', 'line_total')
        read_only_fields = ('id', 'product_name', 'shop', 'model', 'price', 'line_total')

    def get_line_total(self, obj) -> Decimal:
        return obj.product_info.price * obj.quantity


class BasketSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    total_sum = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ('id', 'state', 'items', 'total_sum')

    def get_total_sum(self, obj) -> Decimal:
        return sum((item.product_info.price * item.quantity for item in obj.items.all()), Decimal('0.00'))


class OrderConfirmSerializer(serializers.Serializer):
    basket_id = serializers.PrimaryKeyRelatedField(queryset=Order.objects.filter(state=Order.State.BASKET), source='basket')
    contact_id = serializers.PrimaryKeyRelatedField(queryset=Contact.objects.all(), source='contact')

    def validate_basket(self, value):
        if value.user != self.context['request'].user:
            raise serializers.ValidationError('Корзина должна принадлежать текущему пользователю.')
        if value.state != Order.State.BASKET:
            raise serializers.ValidationError('Переданный заказ не является корзиной.')
        return value

    def validate_contact(self, value):
        if value.user != self.context['request'].user:
            raise serializers.ValidationError('Контакт должен принадлежать текущему пользователю.')
        if value.type != Contact.Type.ADDRESS:
            raise serializers.ValidationError('Для подтверждения заказа нужен контакт типа address.')
        return value


class OrderListSerializer(serializers.ModelSerializer):
    total_sum = serializers.SerializerMethodField()
    items_count = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ('id', 'state', 'created_at', 'items_count', 'total_sum')

    def get_total_sum(self, obj) -> Decimal:
        return sum((item.product_info.price * item.quantity for item in obj.items.all()), Decimal('0.00'))

    def get_items_count(self, obj) -> int:
        return obj.items.count()


class OrderDetailSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    contact = ContactSerializer(read_only=True)
    total_sum = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ('id', 'state', 'created_at', 'updated_at', 'contact', 'items', 'total_sum')

    def get_total_sum(self, obj) -> Decimal:
        return sum((item.product_info.price * item.quantity for item in obj.items.all()), Decimal('0.00'))


class OrderStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ('state',)


class PartnerOrderSerializer(serializers.ModelSerializer):
    items = serializers.SerializerMethodField()
    contact = ContactSerializer(read_only=True)

    class Meta:
        model = Order
        fields = ('id', 'state', 'created_at', 'contact', 'items')

    def get_items(self, obj):
        shop = self.context.get('shop')
        queryset = obj.items.filter(product_info__shop=shop).select_related('product_info__product', 'product_info__shop')
        return OrderItemSerializer(queryset, many=True).data
