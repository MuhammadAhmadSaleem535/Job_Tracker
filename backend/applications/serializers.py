import os

from django.utils import timezone
from rest_framework import serializers

from .models import Application, Note

MAX_RESUME_MB = 5
ALLOWED_EXT = {".pdf", ".doc", ".docx"}


class NoteSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.username", read_only=True)

    class Meta:
        model = Note
        fields = ["id", "text", "author_name", "created_at"]
        read_only_fields = ["id", "author_name", "created_at"]


class ApplicationSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source="job.title", read_only=True)
    company_name = serializers.CharField(source="job.company.name", read_only=True)
    candidate_name = serializers.CharField(source="candidate.username", read_only=True)
    candidate_email = serializers.CharField(source="candidate.email", read_only=True)
    notes = serializers.SerializerMethodField()

    class Meta:
        model = Application
        fields = [
            "id", "job", "job_title", "company_name",
            "candidate_name", "candidate_email",
            "cover_letter", "resume", "status", "position",
            "notes", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "status", "position", "created_at", "updated_at"]

    def get_notes(self, obj):
        # Notes are private to employers; candidates always get an empty list
        request = self.context.get("request")
        profile = getattr(request.user, "profile", None) if request else None
        if profile and profile.role == "employer":
            return NoteSerializer(obj.notes.all(), many=True).data
        return []

    def validate_resume(self, f):
        ext = os.path.splitext(f.name)[1].lower()
        if ext not in ALLOWED_EXT:
            raise serializers.ValidationError("Resume must be a PDF, DOC or DOCX file.")
        if f.size > MAX_RESUME_MB * 1024 * 1024:
            raise serializers.ValidationError(f"Resume must be under {MAX_RESUME_MB} MB.")
        return f

    def validate_job(self, job):
        if not job.is_open:
            raise serializers.ValidationError("This job is closed.")
        if job.deadline and job.deadline < timezone.localdate():
            raise serializers.ValidationError("The deadline for this job has passed.")
        return job

    def validate(self, attrs):
        request = self.context["request"]
        if (
            self.instance is None
            and Application.objects.filter(job=attrs["job"], candidate=request.user).exists()
        ):
            raise serializers.ValidationError({"job": "You have already applied to this job."})
        return attrs


class MoveSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Application.Status.choices)
    position = serializers.IntegerField(min_value=0)