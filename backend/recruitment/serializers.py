from rest_framework import serializers

from .models import Application, Candidate, Interview, JobOpening


class CandidateSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = Candidate
        fields = ["id", "first_name", "last_name", "full_name", "email", "phone", "source", "status", "notes", "created_at"]
        read_only_fields = ["status", "created_at"]

    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"


class ApplicationSerializer(serializers.ModelSerializer):
    candidate_name = serializers.CharField(source="candidate.__str__", read_only=True)
    job_title = serializers.CharField(source="job_opening.title", read_only=True)

    class Meta:
        model = Application
        fields = ["id", "candidate", "candidate_name", "job_opening", "job_title", "stage", "status", "applied_at", "updated_at"]
        read_only_fields = ["stage", "status", "applied_at", "updated_at"]

    def validate(self, attrs):
        opening = attrs.get("job_opening", getattr(self.instance, "job_opening", None))
        if self.instance is None and opening and opening.status != "open":
            raise serializers.ValidationError({"job_opening": "Applications can only be created for open roles."})
        return attrs


class InterviewSerializer(serializers.ModelSerializer):
    interviewer_name = serializers.CharField(source="interviewer.display_name", read_only=True, default=None)

    class Meta:
        model = Interview
        fields = ["id", "application", "scheduled_at", "interviewer", "interviewer_name", "mode", "status", "notes"]
        read_only_fields = ["status"]


class JobOpeningSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)
    hiring_manager_name = serializers.CharField(source="hiring_manager.full_name", read_only=True, default=None)
    application_count = serializers.SerializerMethodField()

    class Meta:
        model = JobOpening
        fields = [
            "id",
            "department",
            "department_name",
            "title",
            "location",
            "employment_type",
            "openings",
            "status",
            "description",
            "hiring_manager",
            "hiring_manager_name",
            "application_count",
            "created_at",
        ]
        read_only_fields = ["status", "created_at"]

    def get_application_count(self, obj):
        return obj.applications.count()

    def validate(self, attrs):
        department = attrs.get("department", getattr(self.instance, "department", None))
        manager = attrs.get("hiring_manager", getattr(self.instance, "hiring_manager", None))
        if manager and department and manager.department_id != department.pk:
            raise serializers.ValidationError({"hiring_manager": "Hiring manager must belong to the opening's department."})
        return attrs
