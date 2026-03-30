
from django.contrib import admin

from .models import Contact, Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('user', 'type', 'contact_summary', 'created_at')
    list_filter = ('type',)
    search_fields = ('user__email',)

    @admin.display(description='Контакт')
    def contact_summary(self, obj):
        if obj.type == Contact.Type.PHONE:
            return obj.value.get('phone', '')
        address_parts = [obj.value.get('city', ''), obj.value.get('street', ''), obj.value.get('house', '')]
        return ', '.join(part for part in address_parts if part)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'state', 'contact', 'created_at')
    list_filter = ('state',)
    list_editable = ('state',)
    search_fields = ('user__email',)
    inlines = [OrderItemInline]
