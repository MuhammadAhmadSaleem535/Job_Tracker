from datetime import timedelta

from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsEmployer
from jobs.models import Job

from .models import Application


class EmployerStatsView(APIView):
    permission_classes = [IsEmployer]

    # GET /api/stats/employer/
    def get(self, request):
        jobs = Job.objects.filter(company__owner=request.user)
        apps = Application.objects.filter(job__company__owner=request.user)

        # Applicants per status
        by_status = {s: 0 for s, _ in Application.Status.choices}
        for row in apps.order_by().values("status").annotate(n=Count("id")):
            by_status[row["status"]] = row["n"]

        # Applicants per job (top 8)
        per_job = [
            {"id": j.id, "title": j.title, "applicants": j.n}
            for j in jobs.annotate(n=Count("applications")).order_by("-n")[:8]
        ]

        # Applications per day, last 14 days (zeros filled in)
        days = 14
        start = timezone.localdate() - timedelta(days=days - 1)
        daily = (
            apps.filter(created_at__date__gte=start)
            .annotate(day=TruncDate("created_at"))
            .order_by()
            .values("day")
            .annotate(n=Count("id"))
        )
        counts = {row["day"]: row["n"] for row in daily}
        over_time = []
        for i in range(days):
            d = start + timedelta(days=i)
            over_time.append({"date": d.isoformat(), "applications": counts.get(d, 0)})

        # Latest 5 applicants
        recent = [
            {
                "id": a.id,
                "candidate_name": a.candidate.username,
                "job_id": a.job_id,
                "job_title": a.job.title,
                "status": a.status,
                "created_at": a.created_at,
            }
            for a in apps.select_related("candidate", "job").order_by("-created_at")[:5]
        ]

        return Response(
            {
                "total_jobs": jobs.count(),
                "open_jobs": jobs.filter(is_open=True).count(),
                "total_applicants": apps.count(),
                "by_status": by_status,
                "per_job": per_job,
                "over_time": over_time,
                "recent": recent,
            }
        )