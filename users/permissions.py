from rest_framework import permissions
from .models import AccessRule

class CustomAccessPermission(permissions.BasePermission):
    """
    Проверяет доступ к ресурсу через AccessRule.
    """
    def has_permission(self, request, view):
        user = request.user
        if not user.is_authenticated:
            return False  # 401 Unauthorized

        resource_name = getattr(view, 'resource_name', None)
        if not resource_name:
            return True  # если ресурс не указан, доступ разрешен

        rules = AccessRule.objects.filter(resource_name=resource_name)
        # Проверка правил по пользователю
        for rule in rules:
            if rule.user == user:
                return True
            if rule.role == 'is_staff' and user.is_staff:
                return True
            if rule.role == 'is_superuser' and user.is_superuser:
                return True

        return False  # 403 Forbidden
