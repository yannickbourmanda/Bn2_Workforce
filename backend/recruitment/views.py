from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from employees.models import Employee
from platform_ops.audit import record_audit
from platform_ops.models import AuditEvent
from platform_ops.permissions import HasPermissionCode

from .models import Application, Candidate, Interview, JobOpening
from .serializers import ApplicationSerializer, CandidateSerializer, InterviewSerializer, JobOpeningSerializer


class BaseRecruitmentViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, HasPermissionCode]
    read_permission_code = "recruitment.view"
    write_permission_code = "recruitment.manage"
    permission_code = "recruitment.manage"
    http_method_names = ["get", "post", "put", "patch", "head", "options"]

    def destroy(self, request, *args, **kwargs):
        return Response(
            {"detail": "Recruitment history cannot be deleted through this API."},
            status=status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def _history(self, entity):
        events = AuditEvent.objects.filter(entity_type=entity.__class__.__name__, entity_id=str(entity.pk))[:50]
        return Response(
            [
                {
                    "id": event.pk,
                    "action": event.action,
                    "summary": event.summary,
                    "actor": event.actor.display_name if event.actor_id else "System",
                    "created_at": event.created_at,
                }
                for event in events
            ]
        )


class JobOpeningViewSet(BaseRecruitmentViewSet):
    queryset = JobOpening.objects.select_related("department", "hiring_manager")
    serializer_class = JobOpeningSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.role_code not in {"hr_manager", "executive"}:
            return queryset.none()
        return queryset

    def perform_create(self, serializer):
        opening = serializer.save()
        record_audit(self.request, "recruitment.opening_create", f"Created opening {opening.title}", opening)

    def perform_update(self, serializer):
        opening = serializer.save()
        record_audit(self.request, "recruitment.opening_update", f"Updated opening {opening.title}", opening)

    @action(detail=True, methods=["post"])
    def transition(self, request, pk=None):
        opening = self.get_object()
        target = request.data.get("status")
        allowed = {"open": {"on_hold", "closed"}, "on_hold": {"open", "closed"}, "closed": set()}
        if target not in allowed.get(opening.status, set()):
            return Response({"detail": "Invalid job-opening status transition."}, status=409)
        opening.status = target
        opening.save(update_fields=["status"])
        record_audit(request, "recruitment.opening_status", f"Changed opening {opening.title} to {target}", opening)
        return Response(self.get_serializer(opening).data)


class CandidateViewSet(BaseRecruitmentViewSet):
    queryset = Candidate.objects.all()
    serializer_class = CandidateSerializer

    def get_queryset(self):
        if self.request.user.role_code != "hr_manager":
            return Candidate.objects.none()
        queryset = super().get_queryset()
        if self.request.query_params.get("q"):
            term = self.request.query_params["q"]
            queryset = queryset.filter(
                Q(first_name__icontains=term) | Q(last_name__icontains=term) | Q(email__icontains=term)
            )
        if self.request.query_params.get("status"):
            queryset = queryset.filter(status=self.request.query_params["status"])
        return queryset

    def perform_create(self, serializer):
        candidate = serializer.save()
        record_audit(self.request, "recruitment.candidate_create", f"Added candidate {candidate}", candidate)

    def perform_update(self, serializer):
        candidate = serializer.save()
        record_audit(self.request, "recruitment.candidate_update", f"Updated candidate {candidate}", candidate)

    @action(detail=True, methods=["post"], url_path="change-status")
    def change_status(self, request, pk=None):
        candidate = self.get_object()
        target = request.data.get("status")
        allowed = {
            "new": {"screening", "rejected", "withdrawn"},
            "screening": {"interview", "rejected", "withdrawn"},
            "interview": {"offer", "rejected", "withdrawn"},
            "offer": {"hired", "rejected", "withdrawn"},
            "hired": set(),
            "rejected": set(),
            "withdrawn": set(),
        }
        if target not in allowed.get(candidate.status, set()):
            return Response({"detail": "Invalid candidate status transition."}, status=409)
        previous = candidate.status
        candidate.status = target
        candidate.save(update_fields=["status"])
        record_audit(
            request,
            "recruitment.candidate_status",
            f"Changed candidate status from {previous} to {target}",
            candidate,
        )
        return Response(self.get_serializer(candidate).data)

    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        return self._history(self.get_object())


class ApplicationViewSet(BaseRecruitmentViewSet):
    queryset = Application.objects.select_related("candidate", "job_opening", "job_opening__hiring_manager")
    serializer_class = ApplicationSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.role_code != "hr_manager":
            return queryset.none()
        if self.request.query_params.get("job_opening"):
            queryset = queryset.filter(job_opening_id=self.request.query_params["job_opening"])
        if self.request.query_params.get("stage"):
            queryset = queryset.filter(stage=self.request.query_params["stage"])
        return queryset

    def perform_create(self, serializer):
        application = serializer.save()
        record_audit(self.request, "recruitment.application_create", f"Applied to {application.job_opening.title}", application)

    @action(detail=True, methods=["post"])
    def transition(self, request, pk=None):
        application = self.get_object()
        target = request.data.get("stage")
        allowed = {
            "applied": {"screening", "rejected"},
            "screening": {"interview", "rejected"},
            "interview": {"offer", "rejected"},
            "offer": {"hired", "rejected"},
            "hired": set(),
            "rejected": set(),
        }
        if target not in allowed.get(application.stage, set()):
            return Response({"detail": "Invalid application-stage transition."}, status=409)
        previous = application.stage
        application.stage = target
        application.save(update_fields=["stage", "updated_at"])
        record_audit(
            request,
            "recruitment.application_stage",
            f"Changed application stage from {previous} to {target}",
            application,
        )
        return Response(self.get_serializer(application).data)

    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        return self._history(self.get_object())


class InterviewViewSet(BaseRecruitmentViewSet):
    queryset = Interview.objects.select_related(
        "application", "application__candidate", "application__job_opening", "application__job_opening__hiring_manager", "interviewer"
    )
    serializer_class = InterviewSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        role = self.request.user.role_code
        if role == "hr_manager":
            return queryset
        if role == "department_manager":
            employee = getattr(self.request.user, "employee", None)
            if employee:
                return queryset.filter(
                    Q(application__job_opening__hiring_manager=employee) | Q(interviewer=self.request.user)
                )
        return queryset.filter(interviewer=self.request.user)

    def perform_create(self, serializer):
        interview = serializer.save()
        record_audit(self.request, "recruitment.interview_create", "Scheduled an interview", interview)

    def perform_update(self, serializer):
        interview = serializer.save()
        record_audit(self.request, "recruitment.interview_update", "Updated an interview", interview)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def transition(self, request, pk=None):
        interview = self.get_object()
        if (
            request.user.role_code != "hr_manager"
            and interview.interviewer_id != request.user.pk
        ):
            return Response({"detail": "Only the assigned interviewer or HR may update this interview."}, status=403)
        target = request.data.get("status")
        allowed = {"scheduled": {"completed", "cancelled"}, "completed": set(), "cancelled": set()}
        if target not in allowed.get(interview.status, set()):
            return Response({"detail": "Invalid interview status transition."}, status=409)
        interview.status = target
        interview.save(update_fields=["status"])
        record_audit(request, "recruitment.interview_status", f"Changed interview to {target}", interview)
        return Response(self.get_serializer(interview).data)
