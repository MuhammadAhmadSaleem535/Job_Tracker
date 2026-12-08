from rest_framework.permissions import BasePermission


def _role(user):
    profile = getattr(user, "profile", None)
    return profile.role if profile else None


class IsEmployer(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and _role(request.user) == "employer")


class IsCandidate(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and _role(request.user) == "candidate")