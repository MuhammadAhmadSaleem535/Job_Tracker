from django.urls import include, path
from rest_framework.routers import SimpleRouter

from .views import JobViewSet, MyCompanyView

router = SimpleRouter()
router.register("jobs", JobViewSet, basename="job")

urlpatterns = [
    path("", include(router.urls)),
    path("company/me/", MyCompanyView.as_view(), name="my-company"),
]