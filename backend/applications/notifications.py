from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Notification


def notify(user, message, job=None):
    Notification.objects.create(user=user, message=message, job=job)


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "message", "job", "is_read", "created_at"]


class NotificationViewSet(viewsets.GenericViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Users only ever see their own notifications
        return Notification.objects.filter(user=self.request.user)

    # GET /api/notifications/
    def list(self, request):
        qs = self.get_queryset()
        return Response(
            {
                "unread": qs.filter(is_read=False).count(),
                "results": self.get_serializer(qs[:30], many=True).data,
            }
        )

    # POST /api/notifications/{id}/read/
    @action(detail=True, methods=["post"])
    def read(self, request, pk=None):
        n = self.get_object()
        n.is_read = True
        n.save(update_fields=["is_read"])
        return Response(status=204)

    # POST /api/notifications/read-all/
    @action(detail=False, methods=["post"], url_path="read-all")
    def read_all(self, request):
        self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response(status=204)