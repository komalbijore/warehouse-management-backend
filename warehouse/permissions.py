
from rest_framework.permissions import BasePermission


class IsAdminRole(BasePermission):
    message = "Only Admin users can perform this action."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.groups.filter(name="Admin").exists()
        )


class IsAdminOrTechnician(BasePermission):
    message = "Only Admin or Technician users can perform this action."

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.groups.filter(
                name__in=["Admin", "Technician"]
            ).exists()
        )