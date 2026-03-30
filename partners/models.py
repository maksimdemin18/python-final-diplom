
from django.conf import settings
from django.db import models


class Shop(models.Model):
    name = models.CharField('Название', max_length=255, unique=True)
    url = models.URLField('Ссылка на каталог', blank=True, null=True)
    filename = models.CharField('Имя файла каталога', max_length=255, blank=True)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='shop')
    state = models.BooleanField('Принимает заказы', default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Магазин'
        verbose_name_plural = 'Магазины'

    def __str__(self) -> str:
        return self.name
