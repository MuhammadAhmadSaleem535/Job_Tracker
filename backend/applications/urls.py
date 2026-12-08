from django.urls import include, path
from rest_framework.routers import SimpleRouter

from .notifications import NotificationViewSet
from .stats import EmployerStatsView
from .views import ApplicationViewSet

router = SimpleRouter()
router.register("applications", ApplicationViewSet, basename="application")
router.register("notifications", NotificationViewSet, basename="notification")

urlpatterns = [
    path("stats/employer/", EmployerStatsView.as_view(), name="employer-stats"),
    path("", include(router.urls)),
]