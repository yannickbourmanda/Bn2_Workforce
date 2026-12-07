from datetime import timedelta

from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework import status
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from platform_ops.audit import record_audit
from platform_ops.models import AuditEvent
from platform_ops.permissions import HasPermissionCode
from platform_ops.scoping import employee_scope, may_view_employee

from .models import Employee
from .serializers import EmployeeDetailSerializer, EmployeeListSerializer, EmployeeWriteSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, HasPermissionCode]
    read_permission_code = "employees.view"
    write_permission_code = "employees.manage"
    permission_code = "employees.manage"

    def get_permissions(self):
        if self.action == "me":
            return [IsAuthenticated()]
        return super().get_permissions()

    def get_queryset(self):
        queryset = Employee.objects.select_related("department", "manager", "user").prefetch_related(
            "team_memberships__team", "employments"
        )
        mine = getattr(self.request.user, "employee", None)
        # Self-service users can always read their own record.
        queryset = employee_scope(self.request.user, queryset)
        if mine is not None:
            queryset = Employee.objects.filter(
                Q(pk__in=queryset.values("pk")) | Q(pk=mine.pk)
            ).select_related("department", "manager", "user")
        params = self.request.query_params
        if params.get("q"):
            term = params["q"]
            queryset = queryset.filter(
                Q(first_name__icontains=term)
                | Q(last_name__icontains=term)
                | Q(work_email__icontains=term)
                | Q(job_title__icontains=term)
                | Q(employee_number__icontains=term)
            )
        if params.get("department"):
            if not params["department"].isdigit():
                raise ValidationError({"department": "Department must be an integer identifier."})
            queryset = queryset.filter(department_id=params["department"])
        if params.get("status"):
            queryset = queryset.filter(status=params["status"])
        if params.get("employment_type"):
            queryset = queryset.filter(employment_type=params["employment_type"])
        if params.get("team"):
            if not params["team"].isdigit():
                raise ValidationError({"team": "Team must be an integer identifier."})
            queryset = queryset.filter(team_memberships__team_id=params["team"], team_memberships__status="active")
        ordering = params.get("ordering")
        allowed = {
            "name": "last_name",
            "-name": "-last_name",
            "hire_date": "hire_date",
            "-hire_date": "-hire_date",
            "job_title": "job_title",
            "-job_title": "-job_title",
            "employee_number": "employee_number",
        }
        if ordering in allowed:
            queryset = queryset.order_by(allowed[ordering])
        return queryset.distinct()

    def get_serializer_class(self):
        if self.action in {"create", "update", "partial_update"}:
            return EmployeeWriteSerializer
        if self.action == "retrieve":
            return EmployeeDetailSerializer
        return EmployeeListSerializer

    def retrieve(self, request, *args, **kwargs):
        employee = self.get_object()
        if not may_view_employee(request.user, employee):
            return Response({"message": "You may not view this employee record."}, status=403)
        return super().retrieve(request, *args, **kwargs)

    def perform_create(self, serializer):
        with transaction.atomic():
            employee = serializer.save()
            from .models import Employment

            Employment.objects.create(
                employee=employee,
                job_title=employee.job_title,
                department=employee.department,
                employment_type=employee.employment_type,
                status=employee.status,
                start_date=employee.hire_date,
                manager=employee.manager,
            )
        record_audit(self.request, "employee.create", f"Created employee {employee.full_name}", employee)

    def perform_update(self, serializer):
        from .models import Employment

        with transaction.atomic():
            before = self.get_object()
            previous = {
                "job_title": before.job_title,
                "department_id": before.department_id,
                "employment_type": before.employment_type,
                "status": before.status,
                "manager_id": before.manager_id,
            }
            employee = serializer.save()
            current = {
                "job_title": employee.job_title,
                "department_id": employee.department_id,
                "employment_type": employee.employment_type,
                "status": employee.status,
                "manager_id": employee.manager_id,
            }
            if previous != current:
                today = timezone.localdate()
                active = Employment.objects.filter(employee=employee, end_date__isnull=True).order_by("-start_date").first()
                if active and active.start_date == today:
                    active.job_title = employee.job_title
                    active.department = employee.department
                    active.employment_type = employee.employment_type
                    active.status = employee.status
                    active.manager = employee.manager
                    active.save()
                else:
                    if active:
                        active.end_date = max(active.start_date, today - timedelta(days=1))
                        active.save(update_fields=["end_date"])
                    Employment.objects.create(
                        employee=employee,
                        job_title=employee.job_title,
                        department=employee.department,
                        employment_type=employee.employment_type,
                        status=employee.status,
                        start_date=today,
                        manager=employee.manager,
                    )
        action_name = "employee.status_change" if previous["status"] != current["status"] else "employee.update"
        record_audit(self.request, action_name, f"Updated employee {employee.full_name}", employee)

    def destroy(self, request, *args, **kwargs):
        return Response(
            {"detail": "Employee records are historical and cannot be deleted. Archive the employee instead."},
            status=status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    @action(detail=True, methods=["get"])
    def activity(self, request, pk=None):
        employee = self.get_object()
        if not may_view_employee(request.user, employee):
            return Response({"message": "You may not view this record."}, status=403)
        events = AuditEvent.objects.filter(entity_type="Employee", entity_id=str(employee.pk))[:50]
        return Response(
            [
                {
                    "id": event.id,
                    "action": event.action,
                    "summary": event.summary,
                    "actor": event.actor.display_name if event.actor_id else "System",
                    "created_at": event.created_at,
                }
                for event in events
            ]
        )

    @action(detail=False, methods=["get"], url_path="me")
    def me(self, request):
        employee = getattr(request.user, "employee", None)
        if employee is None:
            return Response({"message": "This account has no employee record."}, status=404)
        return Response(EmployeeDetailSerializer(employee, context={"request": request}).data)

    @action(detail=True, methods=["post"])
    def archive(self, request, pk=None):
        employee = self.get_object()
        if employee.status == "archived":
            return Response({"detail": "Employee is already archived."}, status=status.HTTP_409_CONFLICT)
        from operations.models import AssetAssignment, OffboardingCase

        if OffboardingCase.objects.filter(employee=employee, status__in=["draft", "in_progress"]).exists():
            return Response({"detail": "Complete the open offboarding case before archiving."}, status=409)
        if AssetAssignment.objects.filter(employee=employee, returned_at__isnull=True).exists():
            return Response({"detail": "Return assigned assets before archiving."}, status=409)
        if employee.direct_reports.exclude(status="archived").exists():
            return Response({"detail": "Reassign direct reports before archiving this employee."}, status=409)
        archive_date = employee.end_date or max(timezone.localdate(), employee.hire_date)
        from .models import Employment

        current_employment = Employment.objects.filter(employee=employee, end_date__isnull=True).order_by("-start_date").first()
        if current_employment and current_employment.start_date > archive_date:
            return Response({"detail": "End date cannot be before the current employment-history period."}, status=409)
        with transaction.atomic():
            employee.status = "archived"
            employee.end_date = archive_date
            employee.save(update_fields=["status", "end_date", "updated_at"])
            employee.team_memberships.filter(status="active").update(status="ended", effective_to=archive_date)
            from .services import record_employment_status_transition

            record_employment_status_transition(
                employee, "archived", employee.end_date, end_period=True
            )
        record_audit(request, "employee.archive", f"Archived employee {employee.full_name}", employee)
        return Response(EmployeeDetailSerializer(employee, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="change-status")
    def change_status(self, request, pk=None):
        employee = self.get_object()
        target = request.data.get("status")
        allowed = {
            "onboarding": {"active"},
            "active": {"on_leave"},
            "on_leave": {"active"},
        }
        if target not in allowed.get(employee.status, set()):
            return Response({"detail": "Invalid employee status transition."}, status=409)
        from .models import Employment

        current_employment = Employment.objects.filter(
            employee=employee, end_date__isnull=True
        ).order_by("-start_date").first()
        if current_employment and current_employment.start_date > timezone.localdate():
            return Response({"detail": "Status cannot change before the current employment period starts."}, status=409)
        previous = employee.status
        employee.status = target
        with transaction.atomic():
            employee.save(update_fields=["status", "updated_at"])
            from .services import record_employment_status_transition

            record_employment_status_transition(employee, target, timezone.localdate())
        record_audit(
            request,
            "employee.status_change",
            f"Changed employee status from {previous} to {target}",
            employee,
        )
        return Response(EmployeeDetailSerializer(employee, context={"request": request}).data)
