from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsEmployerOwnerOrReadOnly(BasePermission):
    """Anyone can read. Only employers can write, and only their own jobs."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        profile = getattr(user, "profile", None)
        return bool(user and user.is_authenticated and profile and profile.role == "employer")

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.company.owner_id == request.user.id