
from django.contrib import admin

from .models import Shop
from .tasks import do_import


@admin.action(description='Запустить импорт каталога')
def run_catalog_import(modeladmin, request, queryset):
    for shop in queryset:
        do_import.delay(shop.id)
    modeladmin.message_user(request, 'Импорт каталога запущен для выбранных магазинов.')


@admin.register(Shop)
class ShopAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'url', 'filename', 'state', 'created_at')
    list_filter = ('state',)
    search_fields = ('name', 'user__email', 'url', 'filename')
    actions = (run_catalog_import,)
