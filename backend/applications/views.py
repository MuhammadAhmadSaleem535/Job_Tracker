from django.db import transaction
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.permissions import IsCandidate, IsEmployer

from .models import Application
from .notifications import notify
from .serializers import ApplicationSerializer, MoveSerializer, NoteSerializer


class ApplicationViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = ApplicationSerializer

    def get_permissions(self):
        # Candidates apply and withdraw; employers move applicants and add notes
        if self.action in ("create", "destroy"):
            return [IsCandidate()]
        if self.action in ("move", "notes"):
            return [IsEmployer()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = Application.objects.select_related(
            "job", "job__company", "candidate"
        ).prefetch_related("notes__author")
        profile = getattr(user, "profile", None)

        # Employers only see applications to their own jobs
        if profile and profile.role == "employer":
            qs = qs.filter(job__company__owner=user)
            job_id = self.request.query_params.get("job")
            if job_id:
                qs = qs.filter(job_id=job_id)
            return qs

        # Candidates only see their own applications
        return qs.filter(candidate=user)

    def perform_create(self, serializer):
        job = serializer.validated_data["job"]
        position = Application.objects.filter(
            job=job, status=Application.Status.APPLIED
        ).count()
        serializer.save(candidate=self.request.user, position=position)

        # Tell the employer someone applied
        notify(
            job.company.owner,
            f"{self.request.user.username} applied to {job.title}",
            job,
        )

    # POST /api/applications/{id}/move/
    @action(detail=True, methods=["post"])
    def move(self, request, pk=None):
        app = self.get_object()
        serializer = MoveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_status = serializer.validated_data["status"]
        new_pos = serializer.validated_data["position"]
        old_status = app.status

        with transaction.atomic():
            # Destination column (same job) without the moved applicant
            dest = list(
                Application.objects.filter(job=app.job, status=new_status)
                .exclude(pk=app.pk)
                .order_by("position", "-created_at")
            )
            new_pos = min(new_pos, len(dest))
            app.status = new_status
            dest.insert(new_pos, app)

            # Renumber the destination column 0..n
            for i, a in enumerate(dest):
                if a.pk == app.pk or a.position != i:
                    a.position = i
                    a.save(update_fields=["status", "position", "updated_at"])

            # Close the gap in the column it left
            if old_status != new_status:
                source = Application.objects.filter(
                    job=app.job, status=old_status
                ).order_by("position", "-created_at")
                for i, a in enumerate(source):
                    if a.position != i:
                        a.position = i
                        a.save(update_fields=["position", "updated_at"])

        # Tell the candidate their status changed (not for reordering in a column)
        if old_status != new_status:
            notify(
                app.candidate,
                f"Your application for {app.job.title} at {app.job.company.name} "
                f"moved to {app.get_status_display()}",
                app.job,
            )

        return Response(self.get_serializer(app).data)

    # GET/POST /api/applications/{id}/notes/
    @action(detail=True, methods=["get", "post"])
    def notes(self, request, pk=None):
        app = self.get_object()
        if request.method == "POST":
            serializer = NoteSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(application=app, author=request.user)
            return Response(serializer.data, status=201)
        return Response(NoteSerializer(app.notes.all(), many=True).data)