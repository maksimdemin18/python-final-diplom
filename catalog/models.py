
from django.db import models


class Category(models.Model):
    name = models.CharField('Название', max_length=255, unique=True)
    shops = models.ManyToManyField('partners.Shop', related_name='categories', blank=True, verbose_name='Магазины')

    class Meta:
        ordering = ['name']
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self) -> str:
        return self.name


class Product(models.Model):
    name = models.CharField('Название', max_length=255)
    description = models.TextField('Описание', blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')

    class Meta:
        ordering = ['name']
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        constraints = [
            models.UniqueConstraint(fields=('name', 'category'), name='unique_product_in_category'),
        ]

    def __str__(self) -> str:
        return self.name


class Parameter(models.Model):
    name = models.CharField('Название', max_length=255, unique=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Параметр'
        verbose_name_plural = 'Параметры'

    def __str__(self) -> str:
        return self.name


class ProductInfo(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='product_infos')
    shop = models.ForeignKey('partners.Shop', on_delete=models.CASCADE, related_name='product_infos')
    external_id = models.PositiveBigIntegerField('Внешний ID')
    model = models.CharField('Модель', max_length=255, blank=True)
    quantity = models.PositiveIntegerField('Остаток', default=0)
    price = models.DecimalField('Цена', max_digits=10, decimal_places=2)
    price_rrc = models.DecimalField('РРЦ', max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['product__name']
        verbose_name = 'Предложение товара'
        verbose_name_plural = 'Предложения товаров'
        constraints = [
            models.UniqueConstraint(fields=('shop', 'external_id'), name='unique_productinfo_per_shop_external_id'),
        ]

    def __str__(self) -> str:
        return f'{self.product.name} / {self.shop.name}'


class ProductParameter(models.Model):
    product_info = models.ForeignKey(ProductInfo, on_delete=models.CASCADE, related_name='parameters')
    parameter = models.ForeignKey(Parameter, on_delete=models.CASCADE, related_name='product_parameters')
    value = models.CharField('Значение', max_length=255)

    class Meta:
        verbose_name = 'Значение параметра товара'
        verbose_name_plural = 'Значения параметров товаров'
        constraints = [
            models.UniqueConstraint(fields=('product_info', 'parameter'), name='unique_parameter_value_for_productinfo'),
        ]

    def __str__(self) -> str:
        return f'{self.parameter.name}: {self.value}'
