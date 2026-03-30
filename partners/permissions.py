
from rest_framework.permissions import BasePermission

from accounts.models import UserType


class IsShopUser(BasePermission):
    message = 'Доступ разрешён только магазинам.'

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.type == UserType.SHOP)
