from rest_framework import serializers

from .models import Company, Job


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ["id", "name", "description", "website", "location"]
        read_only_fields = ["id"]


class JobSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source="company.name", read_only=True)

    class Meta:
        model = Job
        fields = [
            "id", "company", "company_name", "title", "description",
            "location", "job_type", "salary_range", "deadline",
            "is_open", "created_at",
        ]
        read_only_fields = ["id", "company", "company_name", "created_at"]