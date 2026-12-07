import os
from datetime import date
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.conf import settings
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import FileResponse
from django.utils import timezone
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.models import User
from employees.models import Employee, Employment
from platform_ops.audit import record_audit
from platform_ops.models import Notification
from platform_ops.permissions import HasPermissionCode
from platform_ops.scoping import employee_scope

from .models import (
    Asset,
    AssetAssignment,
    AttendanceCorrection,
    AttendanceRecord,
    BreakRecord,
    DailyReport,
    Document,
    DocumentAccessGrant,
    DocumentVersion,
    LeaveRequest,
    LeaveType,
    OffboardingCase,
    OffboardingTask,
    OnboardingCase,
    OnboardingTask,
    Task,
    TaskComment,
    TaskStatusHistory,
    WorkSchedule,
)
from .serializers import (
    AssetAssignSerializer,
    AssetReturnSerializer,
    AssetSerializer,
    AttendanceCorrectionSerializer,
    AttendanceRecordSerializer,
    DailyReportSerializer,
    DocumentGrantCreateSerializer,
    DocumentSerializer,
    DocumentUploadSerializer,
    LeaveRequestSerializer,
    LeaveTypeSerializer,
    OffboardingCaseSerializer,
    OnboardingCaseSerializer,
    OnboardingTaskCreateSerializer,
    OnboardingTaskSerializer,
    OffboardingTaskCreateSerializer,
    OffboardingTaskSerializer,
    TaskCommentCreateSerializer,
    TaskSerializer,
    WorkScheduleSerializer,
)


def _employee_ids(user):
    return employee_scope(user, Employee.objects.all()).values("pk")


def _notify(user, title, message, link=""):
    if user:
        Notification.objects.create(user=user, title=title, message=message, link=link)


def _is_employee_owner(user, employee):
    return bool(employee and employee.user_id == user.pk)


def _attendance_date(employee, moment):
    try:
        organisation_timezone = ZoneInfo(employee.organisation.timezone)
    except ZoneInfoNotFoundError as exc:
        raise ValidationError({"timezone": "The organisation timezone is invalid."}) from exc
    local_date = moment.astimezone(organisation_timezone).date()
    schedule = WorkSchedule.objects.filter(
        employee=employee,
        weekday=local_date.weekday(),
        effective_from__lte=local_date,
    ).filter(Q(effective_to__isnull=True) | Q(effective_to__gte=local_date)).order_by("-effective_from").first()
    if schedule:
        try:
            return moment.astimezone(ZoneInfo(schedule.timezone)).date()
        except ZoneInfoNotFoundError as exc:
            raise ValidationError({"timezone": "The schedule timezone is invalid."}) from exc
    return local_date


class OnboardingViewSet(viewsets.ModelViewSet):
    queryset = OnboardingCase.objects.select_related("employee", "owner").prefetch_related("tasks")
    serializer_class = OnboardingCaseSerializer
    permission_classes = [HasPermissionCode]
    read_permission_code = "onboarding.view"
    write_permission_code = "onboarding.manage"
    permission_code = "onboarding.manage"
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        if self.action == "complete_task" and self.request.user.role_code != "hr_manager":
            return super().get_queryset().filter(tasks__assignee=self.request.user).distinct()
        if self.request.user.role_code != "hr_manager":
            return OnboardingCase.objects.none()
        return super().get_queryset()

    def perform_create(self, serializer):
        case = serializer.save(owner=self.request.user, status="draft")
        record_audit(self.request, "onboarding.create", f"Created onboarding case for {case.employee.full_name}", case)

    def destroy(self, request, *args, **kwargs):
        return Response({"detail": "Onboarding history cannot be deleted."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        case = self.get_object()
        if case.status != "draft":
            return Response({"detail": "Only draft onboarding cases can be started."}, status=409)
        case.status = "in_progress"
        case.save(update_fields=["status"])
        record_audit(request, "onboarding.start", f"Started onboarding for {case.employee.full_name}", case)
        return Response(self.get_serializer(case).data)

    @action(detail=True, methods=["post"], url_path="add-task")
    def add_task(self, request, pk=None):
        case = self.get_object()
        if case.status not in {"draft", "in_progress"}:
            return Response({"detail": "Tasks cannot be added to a closed case."}, status=409)
        serializer = OnboardingTaskCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        task = OnboardingTask.objects.create(
            case=case,
            **serializer.validated_data,
        )
        case.refresh_from_db()
        record_audit(request, "onboarding.task_create", f"Added onboarding task {task.title}", case)
        return Response(self.get_serializer(case).data, status=201)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated], url_path="complete-task")
    def complete_task(self, request, pk=None):
        case = self.get_object()
        task = case.tasks.filter(pk=request.data.get("task_id")).first()
        if task is None:
            return Response({"detail": "Task not found."}, status=404)
        if task.assignee_id != request.user.pk and not request.user.has_perm_code("onboarding.manage"):
            return Response({"detail": "Only the assigned user or an onboarding manager can complete this task."}, status=403)
        if task.required_document and task.document_id is None:
            return Response({"detail": "Attach the required document before completing this task."}, status=409)
        task.status = "done"
        task.completed_at = timezone.now()
        task.save(update_fields=["status", "completed_at"])
        record_audit(request, "onboarding.task_complete", f"Completed onboarding task {task.title}", case)
        return Response(OnboardingTaskSerializer(task).data)

    @action(detail=True, methods=["post"], url_path="attach-document")
    def attach_document(self, request, pk=None):
        case = self.get_object()
        try:
            task = case.tasks.get(pk=request.data.get("task_id"))
            document = Document.objects.get(pk=request.data.get("document_id"))
        except (OnboardingTask.DoesNotExist, Document.DoesNotExist, TypeError, ValueError):
            return Response({"detail": "Task or document not found."}, status=404)
        if document.employee_id not in {None, case.employee_id}:
            return Response({"document_id": "Document is associated with a different employee."}, status=400)
        task.document = document
        task.save(update_fields=["document"])
        record_audit(request, "onboarding.document_attach", f"Attached a document to {task.title}", case)
        return Response(OnboardingTaskSerializer(task).data)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        case = self.get_object()
        if case.status != "in_progress":
            return Response({"detail": "Only in-progress onboarding can be completed."}, status=409)
        if case.tasks.exclude(status="done").exists():
            return Response({"detail": "Complete every checklist task before closing onboarding."}, status=409)
        case.status = "completed"
        case.save(update_fields=["status"])
        record_audit(request, "onboarding.complete", f"Completed onboarding for {case.employee.full_name}", case)
        return Response(self.get_serializer(case).data)


class OffboardingViewSet(viewsets.ModelViewSet):
    queryset = OffboardingCase.objects.select_related("employee", "owner").prefetch_related("tasks")
    serializer_class = OffboardingCaseSerializer
    permission_classes = [HasPermissionCode]
    read_permission_code = "offboarding.view"
    write_permission_code = "offboarding.manage"
    permission_code = "offboarding.manage"
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        if self.action == "complete_task" and self.request.user.role_code != "hr_manager":
            return super().get_queryset().filter(tasks__assignee=self.request.user).distinct()
        if self.action == "revoke_access" and self.request.user.role_code == "it_admin":
            return super().get_queryset()
        if self.request.user.role_code != "hr_manager":
            return OffboardingCase.objects.none()
        return super().get_queryset()

    def perform_create(self, serializer):
        case = serializer.save(owner=self.request.user, status="draft", access_revoked=False)
        record_audit(self.request, "offboarding.create", f"Created offboarding case for {case.employee.full_name}", case)

    def destroy(self, request, *args, **kwargs):
        return Response({"detail": "Offboarding history cannot be deleted."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        case = self.get_object()
        if case.status != "draft":
            return Response({"detail": "Only draft offboarding cases can be started."}, status=409)
        current_employment = Employment.objects.filter(
            employee=case.employee, end_date__isnull=True
        ).order_by("-start_date").first()
        if current_employment and current_employment.start_date > timezone.localdate():
            return Response({"detail": "Offboarding cannot start before the current employment period."}, status=409)
        with transaction.atomic():
            case.status = "in_progress"
            case.save(update_fields=["status"])
            case.employee.status = "offboarding"
            case.employee.save(update_fields=["status", "updated_at"])
            from employees.services import record_employment_status_transition

            record_employment_status_transition(case.employee, "offboarding", timezone.localdate())
        record_audit(request, "offboarding.start", f"Started offboarding for {case.employee.full_name}", case)
        return Response(self.get_serializer(case).data)

    @action(detail=True, methods=["post"], url_path="add-task")
    def add_task(self, request, pk=None):
        case = self.get_object()
        if case.status not in {"draft", "in_progress"}:
            return Response({"detail": "Tasks cannot be added to a closed case."}, status=409)
        serializer = OffboardingTaskCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        task = OffboardingTask.objects.create(
            case=case,
            **serializer.validated_data,
        )
        case.refresh_from_db()
        record_audit(request, "offboarding.task_create", f"Added offboarding task {task.title}", case)
        return Response(self.get_serializer(case).data, status=201)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated], url_path="complete-task")
    def complete_task(self, request, pk=None):
        case = self.get_object()
        task = case.tasks.filter(pk=request.data.get("task_id")).first()
        if task is None:
            return Response({"detail": "Task not found."}, status=404)
        if task.assignee_id != request.user.pk and not request.user.has_perm_code("offboarding.manage"):
            return Response({"detail": "Only the assigned user or an offboarding manager can complete this task."}, status=403)
        task.status = "done"
        task.completed_at = timezone.now()
        task.save(update_fields=["status", "completed_at"])
        record_audit(request, "offboarding.task_complete", f"Completed offboarding task {task.title}", case)
        return Response(OffboardingTaskSerializer(task).data)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated], url_path="revoke-access")
    def revoke_access(self, request, pk=None):
        if request.user.role_code != "it_admin" or not request.user.has_perm_code("assets.manage"):
            return Response({"detail": "Only the IT Administrator can record access revocation."}, status=403)
        case = self.get_object()
        if case.status not in {"in_progress", "draft"}:
            return Response({"detail": "Access status cannot be changed on a closed case."}, status=409)
        case.access_revoked = True
        case.save(update_fields=["access_revoked"])
        record_audit(request, "offboarding.access_revoked", "Recorded access revocation", case)
        _notify(case.owner, "Access revocation recorded", case.employee.full_name, f"/offboarding/{case.pk}")
        return Response(self.get_serializer(case).data)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        case = self.get_object()
        if case.status != "in_progress":
            return Response({"detail": "Only in-progress offboarding can be completed."}, status=409)
        if not case.access_revoked or case.tasks.exclude(status="done").exists():
            return Response({"detail": "Complete all tasks and record access revocation first."}, status=409)
        if AssetAssignment.objects.filter(employee=case.employee, returned_at__isnull=True).exists():
            return Response({"detail": "Return assigned assets before completing offboarding."}, status=409)
        if case.employee.direct_reports.exclude(status="archived").exists():
            return Response({"detail": "Reassign direct reports before completing offboarding."}, status=409)
        today = timezone.localdate()
        if case.last_day > today:
            return Response({"detail": "Offboarding cannot be completed before the recorded last day."}, status=409)
        active_employment = Employment.objects.filter(
            employee=case.employee, end_date__isnull=True
        ).order_by("-start_date").first()
        if active_employment and active_employment.start_date > case.last_day:
            return Response(
                {"detail": "Recorded last day is before the current employment-history period."},
                status=409,
            )
        with transaction.atomic():
            case.status = "completed"
            case.save(update_fields=["status"])
            employee = case.employee
            employee.status = "archived"
            employee.end_date = case.last_day
            employee.save(update_fields=["status", "end_date", "updated_at"])
            from employees.services import record_employment_status_transition

            record_employment_status_transition(
                employee, "archived", employee.end_date, end_period=True
            )
            employee.team_memberships.filter(status="active").update(status="ended", effective_to=today)
        record_audit(request, "offboarding.complete", f"Completed offboarding for {case.employee.full_name}", case)
        return Response(self.get_serializer(case).data)


class AttendanceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AttendanceRecord.objects.select_related("employee").prefetch_related("breaks")
    serializer_class = AttendanceRecordSerializer
    permission_classes = [HasPermissionCode]
    read_permission_code = "attendance.view"
    permission_code = "attendance.manage"

    def get_queryset(self):
        queryset = super().get_queryset().filter(employee_id__in=_employee_ids(self.request.user))
        start = self.request.query_params.get("start_date")
        end = self.request.query_params.get("end_date")
        try:
            if start:
                date.fromisoformat(start)
            if end:
                date.fromisoformat(end)
        except ValueError as exc:
            raise ValidationError({"date": "Dates must use YYYY-MM-DD format."}) from exc
        if start:
            queryset = queryset.filter(date__gte=start)
        if end:
            queryset = queryset.filter(date__lte=end)
        return queryset

    @action(detail=False, methods=["post"], permission_classes=[IsAuthenticated], url_path="check-in")
    def check_in(self, request):
        employee = getattr(request.user, "employee", None)
        if employee is None or employee.status == "archived":
            return Response({"detail": "An active employee record is required."}, status=403)
        now = timezone.now()
        today = _attendance_date(employee, now)
        try:
            with transaction.atomic():
                if AttendanceRecord.objects.select_for_update().filter(
                    employee=employee, check_in__isnull=False, check_out__isnull=True
                ).exists():
                    return Response({"detail": "An attendance session is already active."}, status=409)
                attendance, created = AttendanceRecord.objects.get_or_create(
                    employee=employee,
                    date=today,
                    defaults={
                        "check_in": now,
                        "work_arrangement": employee.work_arrangement,
                        "status": "present",
                    },
                )
                if not created:
                    return Response({"detail": "Attendance has already been checked in for today."}, status=409)
        except IntegrityError:
            return Response({"detail": "Attendance has already been checked in for today."}, status=409)
        record_audit(request, "attendance.check_in", f"Checked in {employee.full_name}", attendance)
        return Response(AttendanceRecordSerializer(attendance).data, status=201)

    @action(detail=False, methods=["post"], permission_classes=[IsAuthenticated], url_path="check-out")
    def check_out(self, request):
        employee = getattr(request.user, "employee", None)
        if employee is None:
            return Response({"detail": "An employee record is required."}, status=403)
        with transaction.atomic():
            attendance = AttendanceRecord.objects.select_for_update().filter(
                employee=employee, check_in__isnull=False, check_out__isnull=True
            ).order_by("-date").first()
            if attendance is None or attendance.check_in is None:
                return Response({"detail": "Check in before checking out."}, status=409)
            if attendance.breaks.filter(end__isnull=True).exists():
                return Response({"detail": "End the active break before checking out."}, status=409)
            attendance.check_out = timezone.now()
            if attendance.check_out <= attendance.check_in:
                return Response({"detail": "Check-out must be later than check-in."}, status=409)
            attendance.save(update_fields=["check_out"])
        record_audit(request, "attendance.check_out", f"Checked out {employee.full_name}", attendance)
        return Response(AttendanceRecordSerializer(attendance).data)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated], url_path="start-break")
    def start_break(self, request, pk=None):
        attendance = self.get_object()
        if not _is_employee_owner(request.user, attendance.employee):
            return Response({"detail": "Only the employee can start their own break."}, status=403)
        try:
            with transaction.atomic():
                attendance = AttendanceRecord.objects.select_for_update().get(pk=attendance.pk)
                if not attendance.check_in or attendance.check_out:
                    return Response({"detail": "A break requires an active attendance session."}, status=409)
                if attendance.breaks.filter(end__isnull=True).exists():
                    return Response({"detail": "A break is already active."}, status=409)
                break_record = BreakRecord.objects.create(
                    attendance=attendance, start=timezone.now(), break_type=request.data.get("break_type", "lunch")
                )
        except IntegrityError:
            return Response({"detail": "A break is already active."}, status=409)
        record_audit(request, "attendance.break_start", "Started attendance break", attendance)
        return Response({"id": break_record.pk, "start": break_record.start, "break_type": break_record.break_type}, status=201)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated], url_path="end-break")
    def end_break(self, request, pk=None):
        attendance = self.get_object()
        if not _is_employee_owner(request.user, attendance.employee):
            return Response({"detail": "Only the employee can end their own break."}, status=403)
        with transaction.atomic():
            attendance = AttendanceRecord.objects.select_for_update().get(pk=attendance.pk)
            break_record = attendance.breaks.select_for_update().filter(end__isnull=True).order_by("-start").first()
            if break_record is None:
                return Response({"detail": "There is no active break."}, status=409)
            break_record.end = timezone.now()
            if break_record.end <= break_record.start:
                return Response({"detail": "Break end must be later than start."}, status=409)
            break_record.save(update_fields=["end"])
        record_audit(request, "attendance.break_end", "Ended attendance break", attendance)
        return Response({"id": break_record.pk, "start": break_record.start, "end": break_record.end})

    @action(detail=False, methods=["get"])
    def timesheets(self, request):
        queryset = self.get_queryset()
        start = request.query_params.get("start_date")
        end = request.query_params.get("end_date")
        try:
            if start:
                date.fromisoformat(start)
            if end:
                date.fromisoformat(end)
        except ValueError as exc:
            raise ValidationError({"date": "Dates must use YYYY-MM-DD format."}) from exc
        if start:
            queryset = queryset.filter(date__gte=start)
        if end:
            queryset = queryset.filter(date__lte=end)
        entries = []
        total_minutes = 0
        for record in queryset:
            minutes = record.worked_minutes
            entries.append(
                {
                    "attendance_id": record.pk,
                    "employee_id": record.employee_id,
                    "date": record.date,
                    "worked_minutes": minutes,
                    "status": record.status,
                }
            )
            total_minutes += minutes or 0
        return Response({"entries": entries, "total_worked_minutes": total_minutes})


class AttendanceCorrectionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AttendanceCorrectionSerializer
    permission_classes = [HasPermissionCode]
    read_permission_code = "attendance.view"
    permission_code = "attendance.manage"

    def get_permissions(self):
        if self.action == "create":
            return [IsAuthenticated()]
        return super().get_permissions()

    def get_queryset(self):
        return AttendanceCorrection.objects.select_related("attendance__employee", "requested_by", "reviewed_by").filter(
            attendance__employee_id__in=_employee_ids(self.request.user)
        )

    def create(self, request, *args, **kwargs):
        employee = getattr(request.user, "employee", None)
        if employee is None:
            return Response({"detail": "An employee record is required."}, status=403)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        attendance = serializer.validated_data["attendance"]
        if attendance.employee_id != employee.pk:
            return Response({"detail": "You may only request corrections to your own attendance."}, status=403)
        correction = serializer.save(requested_by=request.user)
        record_audit(request, "attendance.correction_request", "Requested an attendance correction", correction.attendance)
        return Response(self.get_serializer(correction).data, status=201)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        return self._decide(request, approved=True)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        return self._decide(request, approved=False)

    def _decide(self, request, approved):
        correction = self.get_object()
        if correction.requested_by_id == request.user.pk:
            return Response({"detail": "A correction requester cannot approve their own request."}, status=403)
        if correction.status != "pending":
            return Response({"detail": "Only pending corrections can be reviewed."}, status=409)
        reason = request.data.get("reason", "")
        with transaction.atomic():
            correction = AttendanceCorrection.objects.select_for_update().get(pk=correction.pk)
            if correction.status != "pending":
                return Response({"detail": "Only pending corrections can be reviewed."}, status=409)
            if approved:
                attendance = correction.attendance
                original = {
                    "check_in": attendance.check_in.isoformat() if attendance.check_in else None,
                    "check_out": attendance.check_out.isoformat() if attendance.check_out else None,
                    "notes": attendance.notes,
                }
                check_in = correction.proposed_check_in or attendance.check_in
                check_out = correction.proposed_check_out or attendance.check_out
                if check_in and check_out and check_out <= check_in:
                    return Response({"detail": "Corrected check-out must be later than check-in."}, status=400)
                if attendance.breaks.filter(end__isnull=True).exists():
                    return Response({"detail": "End attendance breaks before applying a correction."}, status=409)
                attendance.check_in = check_in
                attendance.check_out = check_out
                if correction.proposed_notes:
                    attendance.notes = correction.proposed_notes
                attendance.save(update_fields=["check_in", "check_out", "notes"])
                correction.original_values = original
                correction.status = "approved"
            else:
                correction.status = "rejected"
            correction.reviewed_by = request.user
            correction.reviewed_at = timezone.now()
            correction.decision_reason = reason
            correction.save(update_fields=["original_values", "status", "reviewed_by", "reviewed_at", "decision_reason"])
        record_audit(request, "attendance.correction_decision", f"{correction.status.title()} attendance correction", correction.attendance)
        _notify(correction.requested_by, "Attendance correction reviewed", correction.status.title(), f"/attendance-corrections/{correction.pk}")
        return Response(self.get_serializer(correction).data)


class WorkScheduleViewSet(viewsets.ModelViewSet):
    serializer_class = WorkScheduleSerializer
    permission_classes = [HasPermissionCode]
    read_permission_code = "attendance.view"
    write_permission_code = "attendance.manage"
    permission_code = "attendance.manage"

    def get_queryset(self):
        return WorkSchedule.objects.select_related("employee").filter(employee_id__in=_employee_ids(self.request.user))

    def perform_create(self, serializer):
        schedule = serializer.save()
        record_audit(self.request, "schedule.create", f"Created schedule for {schedule.employee.full_name}", schedule)

    def perform_update(self, serializer):
        schedule = serializer.save()
        record_audit(self.request, "schedule.update", f"Updated schedule for {schedule.employee.full_name}", schedule)

    def destroy(self, request, *args, **kwargs):
        return Response({"detail": "Schedule history cannot be deleted."}, status=405)




class LeaveRequestViewSet(viewsets.ModelViewSet):
    queryset = LeaveRequest.objects.select_related("employee", "leave_type", "approver")
    serializer_class = LeaveRequestSerializer
    permission_classes = [HasPermissionCode]
    read_permission_code = "leave.view"
    write_permission_code = "leave.approve"
    permission_code = "leave.approve"
    http_method_names = ["get", "post", "head", "options"]

    def get_permissions(self):
        if self.action in {"create", "cancel"}:
            return [IsAuthenticated()]
        return super().get_permissions()

    def get_queryset(self):
        return super().get_queryset().filter(employee_id__in=_employee_ids(self.request.user))

    def create(self, request, *args, **kwargs):
        employee = getattr(request.user, "employee", None)
        if employee is None:
            return Response({"detail": "An employee record is required."}, status=403)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        leave = serializer.save(employee=employee)
        record_audit(request, "leave.submit", f"Submitted a {leave.leave_type.name} request", leave)
        return Response(self.get_serializer(leave).data, status=201)

    def _decide(self, request, leave, decision):
        if leave.employee.user_id == request.user.pk:
            return Response({"detail": "You cannot decide your own leave request."}, status=403)
        if leave.status != "pending":
            return Response({"detail": "Only pending requests can be decided."}, status=409)
        if decision == "rejected" and not str(request.data.get("reason", "")).strip():
            return Response({"reason": "A reason is required when rejecting a request."}, status=400)
        with transaction.atomic():
            leave = LeaveRequest.objects.select_for_update().get(pk=leave.pk)
            if leave.status != "pending":
                return Response({"detail": "Only pending requests can be decided."}, status=409)
            leave.status = decision
            leave.approver = request.user
            leave.decision_reason = request.data.get("reason", "")
            leave.decided_at = timezone.now()
            leave.save(update_fields=["status", "approver", "decision_reason", "decided_at"])
        record_audit(request, f"leave.{decision}", f"{decision.title()} leave request", leave)
        _notify(leave.employee.user, "Leave request updated", leave.status.title(), f"/leave-requests/{leave.pk}")
        return Response(self.get_serializer(leave).data)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        return self._decide(request, self.get_object(), "approved")

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        return self._decide(request, self.get_object(), "rejected")

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def cancel(self, request, pk=None):
        leave = self.get_object()
        if leave.employee.user_id != request.user.pk:
            return Response({"detail": "Only the requester can cancel this leave request."}, status=403)
        if leave.status == "pending":
            leave.status = "cancelled"
        elif leave.status == "approved":
            leave.status = "cancellation_requested"
        else:
            return Response({"detail": "This request cannot be cancelled in its current state."}, status=409)
        leave.cancellation_reason = request.data.get("reason", "")
        leave.save(update_fields=["status", "cancellation_reason"])
        record_audit(request, "leave.cancel_request", "Requested leave cancellation", leave)
        return Response(self.get_serializer(leave).data)

    @action(detail=True, methods=["post"], url_path="confirm-cancellation")
    def confirm_cancellation(self, request, pk=None):
        leave = self.get_object()
        if leave.employee.user_id == request.user.pk:
            return Response({"detail": "You cannot approve your own cancellation."}, status=403)
        if leave.status != "cancellation_requested":
            return Response({"detail": "No cancellation is pending."}, status=409)
        leave.status = "cancelled"
        leave.approver = request.user
        leave.decision_reason = request.data.get("reason", "")
        leave.decided_at = timezone.now()
        leave.save(update_fields=["status", "approver", "decision_reason", "decided_at"])
        record_audit(request, "leave.cancellation_approved", "Approved leave cancellation", leave)
        return Response(self.get_serializer(leave).data)


class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [HasPermissionCode]
    read_permission_code = "tasks.view"
    write_permission_code = "tasks.manage"
    permission_code = "tasks.manage"
    http_method_names = ["get", "post", "put", "patch", "head", "options"]

    def get_queryset(self):
        employee_ids = _employee_ids(self.request.user)
        queryset = Task.objects.select_related("assignee", "created_by", "department").prefetch_related(
            "comments__author", "status_history__actor"
        )
        role = self.request.user.role_code
        if role in {"hr_manager", "executive"}:
            return queryset
        if role == "department_manager":
            department_ids = Employee.objects.filter(pk__in=employee_ids).values("department_id")
            return queryset.filter(
                Q(assignee_id__in=employee_ids) | Q(department_id__in=department_ids) | Q(created_by=self.request.user)
            ).distinct()
        return queryset.filter(Q(assignee_id__in=employee_ids) | Q(created_by=self.request.user)).distinct()

    def _validate_assignment_scope(self, assignee, department):
        if self.request.user.role_code == "hr_manager":
            return
        scoped_ids = employee_scope(self.request.user, Employee.objects.all()).values("pk")
        if assignee and not Employee.objects.filter(pk=assignee.pk, pk__in=scoped_ids).exists():
            raise PermissionDenied("Assignee is outside your authorised scope.")
        if department and not Employee.objects.filter(department=department, pk__in=scoped_ids).exists():
            raise PermissionDenied("Department is outside your authorised scope.")
        if self.request.user.role_code == "team_leader" and assignee is None:
            raise PermissionDenied("Team leaders must assign tasks to a member in their team.")

    def perform_create(self, serializer):
        department = serializer.validated_data.get("department")
        assignee = serializer.validated_data.get("assignee")
        department = department or (assignee.department if assignee else None)
        self._validate_assignment_scope(assignee, department)
        task = serializer.save(
            created_by=self.request.user,
            department=department,
        )
        record_audit(self.request, "task.create", f"Created task {task.title}", task)

    def perform_update(self, serializer):
        department = serializer.validated_data.get("department", serializer.instance.department)
        assignee = serializer.validated_data.get("assignee", serializer.instance.assignee)
        self._validate_assignment_scope(assignee, department)
        task = serializer.save()
        record_audit(self.request, "task.update", f"Updated task {task.title}", task)

    def destroy(self, request, *args, **kwargs):
        return Response({"detail": "Task history cannot be deleted."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def transition(self, request, pk=None):
        task = self.get_object()
        is_assignee = task.assignee and task.assignee.user_id == request.user.pk
        if not request.user.has_perm_code("tasks.manage") and not is_assignee:
            return Response({"detail": "Only the assignee or an authorised task manager may change status."}, status=403)
        target = request.data.get("status")
        allowed = {
            "todo": {"in_progress", "cancelled"},
            "in_progress": {"blocked", "review", "done", "cancelled"},
            "blocked": {"in_progress", "cancelled"},
            "review": {"in_progress", "done"},
            "done": set(),
            "cancelled": set(),
        }
        if target not in allowed.get(task.status, set()):
            return Response({"detail": "Invalid task status transition."}, status=409)
        previous = task.status
        task.status = target
        task.completed_at = timezone.now() if target == "done" else None
        with transaction.atomic():
            task.save(update_fields=["status", "completed_at"])
            TaskStatusHistory.objects.create(task=task, actor=request.user, from_status=previous, to_status=target)
        record_audit(request, "task.status_change", f"Changed task {task.title} to {target}", task)
        return Response(self.get_serializer(task).data)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated], url_path="add-comment")
    def comment(self, request, pk=None):
        task = self.get_object()
        serializer = TaskCommentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = TaskComment.objects.create(task=task, author=request.user, content=serializer.validated_data["content"])
        record_audit(request, "task.comment", f"Added a comment to {task.title}", task)
        return Response({"id": comment.pk, "content": comment.content, "created_at": comment.created_at}, status=201)


class DailyReportViewSet(viewsets.ModelViewSet):
    serializer_class = DailyReportSerializer
    permission_classes = [HasPermissionCode]
    read_permission_code = "tasks.view"
    write_permission_code = "tasks.manage"
    permission_code = "tasks.manage"
    http_method_names = ["get", "post", "head", "options"]

    def get_permissions(self):
        if self.action in {"create", "submit"}:
            return [IsAuthenticated()]
        return super().get_permissions()

    def get_queryset(self):
        return DailyReport.objects.select_related("employee", "reviewer").filter(employee_id__in=_employee_ids(self.request.user))

    def create(self, request, *args, **kwargs):
        employee = getattr(request.user, "employee", None)
        if employee is None:
            return Response({"detail": "An employee record is required."}, status=403)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        report = serializer.save(employee=employee)
        record_audit(request, "daily_report.create", f"Created daily report for {report.date}", report)
        return Response(self.get_serializer(report).data, status=201)

    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        report = self.get_object()
        if report.employee.user_id != request.user.pk:
            return Response({"detail": "Only the report owner can submit it."}, status=403)
        if report.status not in {"draft", "rejected"}:
            return Response({"detail": "Only draft or returned reports can be submitted."}, status=409)
        report.status = "submitted"
        report.save(update_fields=["status"])
        record_audit(request, "daily_report.submit", f"Submitted daily report for {report.date}", report)
        return Response(self.get_serializer(report).data)

    @action(detail=True, methods=["post"])
    def review(self, request, pk=None):
        report = self.get_object()
        if report.employee.user_id == request.user.pk:
            return Response({"detail": "You cannot review your own report."}, status=403)
        if report.status != "submitted":
            return Response({"detail": "Only submitted reports can be reviewed."}, status=409)
        decision = request.data.get("decision")
        if decision not in {"reviewed", "rejected"}:
            return Response({"decision": "Choose reviewed or rejected."}, status=400)
        report.status = decision
        report.reviewer = request.user
        report.reviewed_at = timezone.now()
        report.feedback = request.data.get("feedback", "")
        report.save(update_fields=["status", "reviewer", "reviewed_at", "feedback"])
        record_audit(request, "daily_report.review", f"{decision.title()} daily report", report)
        return Response(self.get_serializer(report).data)


class AssetViewSet(viewsets.ModelViewSet):
    queryset = Asset.objects.prefetch_related("assignments__employee")
    serializer_class = AssetSerializer
    permission_classes = [HasPermissionCode]
    read_permission_code = "assets.view"
    write_permission_code = "assets.manage"
    permission_code = "assets.manage"

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.query_params.get("status"):
            queryset = queryset.filter(status=self.request.query_params["status"])
        if self.request.query_params.get("category"):
            queryset = queryset.filter(category__iexact=self.request.query_params["category"])
        if self.request.query_params.get("q"):
            term = self.request.query_params["q"]
            queryset = queryset.filter(Q(name__icontains=term) | Q(serial_number__icontains=term))
        return queryset

    def perform_create(self, serializer):
        asset = serializer.save()
        record_audit(self.request, "asset.create", f"Created asset {asset.name}", asset)

    def perform_update(self, serializer):
        asset = serializer.save()
        record_audit(self.request, "asset.update", f"Updated asset {asset.name}", asset)

    def destroy(self, request, *args, **kwargs):
        return Response({"detail": "Asset history cannot be deleted."}, status=405)

    @action(detail=True, methods=["post"])
    def transition(self, request, pk=None):
        asset = self.get_object()
        target = request.data.get("status")
        allowed = {
            "available": {"maintenance", "retired"},
            "maintenance": {"available", "retired"},
            "assigned": set(),
            "retired": set(),
        }
        if target not in allowed.get(asset.status, set()):
            return Response({"detail": "Invalid asset status transition."}, status=409)
        if asset.assignments.filter(returned_at__isnull=True).exists():
            return Response({"detail": "Return the active assignment before changing asset status."}, status=409)
        asset.status = target
        asset.save(update_fields=["status"])
        record_audit(request, "asset.status_change", f"Changed asset {asset.name} to {target}", asset)
        return Response(self.get_serializer(asset).data)

    @action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        asset = self.get_object()
        serializer = AssetAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        employee = serializer.validated_data["employee"]
        if employee.status in {"archived", "offboarding"}:
            return Response({"detail": "Employees in offboarding cannot receive new assets."}, status=400)
        with transaction.atomic():
            asset = Asset.objects.select_for_update().get(pk=asset.pk)
            if asset.status != "available" or asset.assignments.filter(returned_at__isnull=True).exists():
                return Response({"detail": "Asset is not available for assignment."}, status=409)
            assignment = AssetAssignment.objects.create(
                asset=asset,
                employee=employee,
                condition_out=serializer.validated_data["condition_out"],
                notes=serializer.validated_data.get("notes", ""),
            )
            asset.status = "assigned"
            asset.save(update_fields=["status"])
        record_audit(request, "asset.assign", f"Assigned {asset.name} to {employee.full_name}", assignment)
        _notify(employee.user, "Asset assigned", asset.name, f"/assets/{asset.pk}")
        return Response({"id": assignment.pk, "asset": asset.pk, "employee": employee.pk}, status=201)

    @action(detail=True, methods=["post"], url_path="return")
    def return_asset(self, request, pk=None):
        asset = self.get_object()
        serializer = AssetReturnSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            asset = Asset.objects.select_for_update().get(pk=asset.pk)
            assignment = asset.assignments.filter(returned_at__isnull=True).select_related("employee").first()
            if assignment is None:
                return Response({"detail": "Asset has no active assignment."}, status=409)
            assignment.returned_at = timezone.now()
            assignment.condition_in = serializer.validated_data["condition_in"]
            if serializer.validated_data.get("notes"):
                assignment.notes = serializer.validated_data["notes"]
            assignment.save(update_fields=["returned_at", "condition_in", "notes"])
            asset.status = "available"
            asset.condition = assignment.condition_in
            asset.save(update_fields=["status", "condition"])
        record_audit(request, "asset.return", f"Returned {asset.name} from {assignment.employee.full_name}", assignment)
        _notify(assignment.employee.user, "Asset returned", asset.name, f"/assets/{asset.pk}")
        return Response({"id": assignment.pk, "asset": asset.pk, "returned_at": assignment.returned_at})


class DocumentViewSet(viewsets.ModelViewSet):
    serializer_class = DocumentSerializer
    permission_classes = [HasPermissionCode]
    read_permission_code = "documents.view"
    write_permission_code = "documents.manage"
    permission_code = "documents.manage"
    http_method_names = ["get", "post", "put", "patch", "head", "options"]

    def get_queryset(self):
        queryset = Document.objects.select_related("employee", "owner").prefetch_related("versions", "access_grants")
        if self.request.user.role_code == "hr_manager":
            return queryset
        own_employee = getattr(self.request.user, "employee", None)
        access = Q(owner=self.request.user) | Q(
            access_grants__user=self.request.user,
            access_grants__expires_at__isnull=True,
        ) | Q(
            access_grants__user=self.request.user,
            access_grants__expires_at__gt=timezone.now(),
        )
        if own_employee:
            access |= Q(employee=own_employee)
        return queryset.filter(access).distinct()

    def perform_create(self, serializer):
        document = serializer.save(owner=self.request.user)
        record_audit(self.request, "document.create", f"Created document metadata for {document.title}", document)

    def perform_update(self, serializer):
        document = serializer.save()
        record_audit(self.request, "document.update", f"Updated document metadata for {document.title}", document)

    def destroy(self, request, *args, **kwargs):
        return Response({"detail": "Document records cannot be deleted through this API."}, status=405)

    @action(detail=True, methods=["post"], url_path="upload-version")
    def upload_version(self, request, pk=None):
        document = self.get_object()
        serializer = DocumentUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        upload = serializer.validated_data["file"]
        self._validate_upload(upload)
        with transaction.atomic():
            document = Document.objects.select_for_update().get(pk=document.pk)
            version = (document.versions.order_by("-version").values_list("version", flat=True).first() or 0) + 1
            record = DocumentVersion.objects.create(
                document=document,
                version=version,
                file=upload,
                original_name=os.path.basename(upload.name.replace("\\", "/"))[:240],
                mime_type=upload.content_type or "",
                size=upload.size,
                uploaded_by=request.user,
                notes=serializer.validated_data.get("notes", ""),
            )
            document.current_version = version
            document.save(update_fields=["current_version", "updated_at"])
        record_audit(request, "document.upload", f"Uploaded {document.title} version {version}", document)
        return Response(
            {"id": record.pk, "document": document.pk, "version": version, "size": record.size},
            status=201,
        )

    @action(detail=True, methods=["get"])
    def download(self, request, pk=None):
        document = self.get_object()
        requested_version = request.query_params.get("version", document.current_version)
        try:
            version_number = int(requested_version)
        except (TypeError, ValueError) as exc:
            raise ValidationError({"version": "Version must be an integer."}) from exc
        version = document.versions.filter(version=version_number).first()
        if version is None or not version.file:
            return Response({"detail": "Document version not found."}, status=404)
        file_handle = version.file.open("rb")
        response = FileResponse(file_handle, as_attachment=True, filename=version.original_name or Path(version.file.name).name)
        response["Content-Type"] = version.mime_type or "application/octet-stream"
        record_audit(request, "document.download", f"Downloaded {document.title} version {version_number}", document)
        return response

    @action(detail=True, methods=["post"], url_path="grant-access")
    def grant_access(self, request, pk=None):
        document = self.get_object()
        serializer = DocumentGrantCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        expires_at = serializer.validated_data.get("expires_at")
        grant, created = DocumentAccessGrant.objects.get_or_create(
            document=document, user=user, defaults={"granted_by": request.user, "expires_at": expires_at}
        )
        if not created:
            return Response({"detail": "Access has already been granted."}, status=409)
        record_audit(request, "document.grant", f"Granted document access to {user.email}", document)
        return Response({"document": document.pk, "user": user.pk, "expires_at": grant.expires_at}, status=201)

    @action(detail=True, methods=["post"], url_path="revoke-access")
    def revoke_access(self, request, pk=None):
        document = self.get_object()
        try:
            grant = document.access_grants.get(user_id=request.data.get("user_id"))
        except (DocumentAccessGrant.DoesNotExist, TypeError, ValueError):
            return Response({"detail": "Document access grant not found."}, status=404)
        grant.delete()
        record_audit(request, "document.revoke", "Revoked document access", document)
        return Response(status=204)

    @staticmethod
    def _validate_upload(upload):
        allowed = {
            ".pdf": ("application/pdf", b"%PDF-"),
            ".png": ("image/png", b"\x89PNG\r\n\x1a\n"),
            ".jpg": ("image/jpeg", b"\xff\xd8\xff"),
            ".jpeg": ("image/jpeg", b"\xff\xd8\xff"),
            ".txt": ("text/plain", None),
        }
        extension = Path(upload.name).suffix.lower()
        if extension not in allowed:
            raise ValidationError({"file": "Only PDF, PNG, JPEG, and plain-text files are accepted."})
        if upload.size <= 0 or upload.size > settings.FILE_UPLOAD_MAX_MEMORY_SIZE:
            raise ValidationError({"file": "File size must be between 1 byte and 5 MB."})
        expected_mime, signature = allowed[extension]
        declared_mime = (upload.content_type or "").lower()
        if declared_mime and declared_mime not in {expected_mime, "application/octet-stream"}:
            raise ValidationError({"file": "File MIME type does not match its extension."})
        header = upload.read(16)
        upload.seek(0)
        if signature and not header.startswith(signature):
            raise ValidationError({"file": "File content does not match its extension."})
        if extension == ".txt" and b"\x00" in header:
            raise ValidationError({"file": "Binary files are not accepted as plain text."})


class LeaveTypeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = LeaveType.objects.filter(is_active=True)
    serializer_class = LeaveTypeSerializer
    permission_classes = [HasPermissionCode]
    permission_code = "leave.view"
