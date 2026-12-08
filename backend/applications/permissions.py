from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    """Allow access only to the user who owns the application."""

    def has_object_permission(self, request, view, obj):
        # Application has .user; Note and Contact reach the user through .application
        owner = obj.user if hasattr(obj, "user") else obj.application.user
        return owner == request.user