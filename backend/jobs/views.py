
import os

from django.db.models import Q
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsCandidate, IsEmployer

from .matching import score_resume
from .models import Company, Job
from .permissions import IsEmployerOwnerOrReadOnly
from .resume_text import extract_text
from .serializers import CompanySerializer, JobSerializer


MATCH_EXT = {".pdf", ".docx", ".txt"}
MATCH_MAX_MB = 5


class JobViewSet(viewsets.ModelViewSet):
    serializer_class = JobSerializer
    permission_classes = [IsEmployerOwnerOrReadOnly]

    def get_queryset(self):
        qs = Job.objects.select_related("company")

        # Public list: open jobs only, with optional filters.
        if self.action == "list":
            qs = qs.filter(is_open=True)
            params = self.request.query_params

            if params.get("search"):
                search = params["search"]
                qs = qs.filter(
                    Q(title__icontains=search)
                    | Q(company__name__icontains=search)
                    | Q(description__icontains=search)
                )

            if params.get("location"):
                qs = qs.filter(location__icontains=params["location"])

            if params.get("job_type"):
                qs = qs.filter(job_type=params["job_type"])

        return qs

    def perform_create(self, serializer):
        company = getattr(self.request.user, "company", None)

        if company is None:
            raise ValidationError(
                {"detail": "Create your company profile first."}
            )

        serializer.save(company=company)

    # GET /api/jobs/mine/
    # Returns the employer's own jobs, both open and closed.
    @action(
        detail=False,
        methods=["get"],
        permission_classes=[IsEmployer],
    )
    def mine(self, request):
        qs = (
            Job.objects
            .filter(company__owner=request.user)
            .select_related("company")
        )

        return Response(
            self.get_serializer(qs, many=True).data
        )

    # POST /api/jobs/{id}/match/
    # Candidate uploads a resume. The uploaded file is not saved.
    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsCandidate],
    )
    def match(self, request, pk=None):
        job = self.get_object()

        upload = request.FILES.get("resume")

        if upload is None:
            raise ValidationError(
                {"resume": "Please attach your resume."}
            )

        # Validate file extension.
        ext = os.path.splitext(upload.name)[1].lower()

        if ext not in MATCH_EXT:
            raise ValidationError(
                {"resume": "Use a PDF, DOCX or TXT file."}
            )

        # Validate file size.
        if upload.size > MATCH_MAX_MB * 1024 * 1024:
            raise ValidationError(
                {
                    "resume": (
                        f"File must be under {MATCH_MAX_MB} MB."
                    )
                }
            )

        # Extract text from the uploaded resume.
        try:
            resume_text = extract_text(upload)
        except Exception:
            raise ValidationError(
                {
                    "resume": (
                        "Could not read that file. "
                        "Try exporting your resume again."
                    )
                }
            )

        # Ensure the document contains enough readable text.
        if len(resume_text.split()) < 30:
            raise ValidationError(
                {
                    "resume": (
                        "Not enough readable text found. "
                        "Scanned images are not supported, so use "
                        "a text-based PDF, DOCX or TXT."
                    )
                }
            )

        # Include the job title once, together with its description.
        job_text = f"{job.title} {job.description}"

        result = score_resume(
            resume_text=resume_text,
            job_text=job_text,
        )

        if result is None:
            raise ValidationError(
                {
                    "detail": (
                        "This job description is too short "
                        "to analyse."
                    )
                }
            )

        return Response(result)


class MyCompanyView(APIView):
    permission_classes = [IsEmployer]

    # GET /api/company/me/
    def get(self, request):
        company = getattr(request.user, "company", None)

        if company is None:
            return Response(
                {"detail": "No company yet."},
                status=404,
            )

        return Response(
            CompanySerializer(company).data
        )

    # PUT /api/company/me/
    # Creates or updates the employer's company profile.
    def put(self, request):
        company = getattr(request.user, "company", None)

        serializer = CompanySerializer(
            company,
            data=request.data,
        )

        serializer.is_valid(raise_exception=True)
        serializer.save(owner=request.user)

        return Response(serializer.data)
