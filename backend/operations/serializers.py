from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.db.models import Q
from rest_framework import serializers

from accounts.models import User
from employees.models import Employee

from .models import (
    Asset,
    AssetAssignment,
    AttendanceCorrection,
    AttendanceRecord,
    BreakRecord,
    DailyReport,
    Document,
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


class OnboardingTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = OnboardingTask
        fields = [
            "id", "case", "title", "category", "assignee", "due_date", "status", "required_document",
            "document", "completed_at",
        ]


class OnboardingTaskCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=160)
    category = serializers.CharField(max_length=60, required=False, default="general")
    assignee = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), required=False, allow_null=True)
    due_date = serializers.DateField(required=False, allow_null=True)
    required_document = serializers.BooleanField(required=False, default=False)
    document = serializers.PrimaryKeyRelatedField(queryset=Document.objects.all(), required=False, allow_null=True)


class OnboardingCaseSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    tasks = OnboardingTaskSerializer(many=True, read_only=True)

    class Meta:
        model = OnboardingCase
        fields = ["id", "employee", "employee_name", "start_date", "status", "owner", "notes", "progress", "tasks", "created_at"]
        read_only_fields = ["status", "owner"]

    def validate(self, attrs):
        employee = attrs.get("employee")
        if employee and OnboardingCase.objects.filter(
            employee=employee, status__in=["draft", "in_progress"]
        ).exists():
            raise serializers.ValidationError({"employee": "This employee already has an open onboarding case."})
        return attrs


class OffboardingTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = OffboardingTask
        fields = ["id", "case", "title", "category", "assignee", "due_date", "status", "completed_at"]


class OffboardingTaskCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=160)
    category = serializers.CharField(max_length=60, required=False, default="general")
    assignee = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), required=False, allow_null=True)
    due_date = serializers.DateField(required=False, allow_null=True)


class OffboardingCaseSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    tasks = OffboardingTaskSerializer(many=True, read_only=True)

    class Meta:
        model = OffboardingCase
        fields = [
            "id",
            "employee",
            "employee_name",
            "last_day",
            "reason",
            "status",
            "owner",
            "access_revoked",
            "notes",
            "progress",
            "tasks",
            "created_at",
        ]
        read_only_fields = ["status", "owner", "access_revoked"]

    def validate(self, attrs):
        employee = attrs.get("employee", getattr(self.instance, "employee", None))
        last_day = attrs.get("last_day", getattr(self.instance, "last_day", None))
        if employee and last_day and last_day < employee.hire_date:
            raise serializers.ValidationError({"last_day": "Last day cannot be before the hire date."})
        if employee and self.instance is None and OffboardingCase.objects.filter(
            employee=employee, status__in=["draft", "in_progress"]
        ).exists():
            raise serializers.ValidationError({"employee": "This employee already has an open offboarding case."})
        return attrs


class BreakRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = BreakRecord
        fields = ["id", "attendance", "start", "end", "break_type"]


class AttendanceRecordSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    breaks = BreakRecordSerializer(many=True, read_only=True)
    worked_minutes = serializers.IntegerField(read_only=True)

    class Meta:
        model = AttendanceRecord
        fields = [
            "id",
            "employee",
            "employee_name",
            "date",
            "check_in",
            "check_out",
            "work_arrangement",
            "status",
            "notes",
            "breaks",
            "worked_minutes",
        ]
        read_only_fields = ["check_in", "check_out"]


class AttendanceCorrectionSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="attendance.employee.full_name", read_only=True)

    class Meta:
        model = AttendanceCorrection
        fields = [
            "id", "attendance", "employee_name", "requested_by", "proposed_check_in", "proposed_check_out",
            "proposed_notes", "reason", "status", "reviewed_by", "reviewed_at", "decision_reason", "created_at",
        ]
        read_only_fields = ["requested_by", "status", "reviewed_by", "reviewed_at", "decision_reason"]

    def validate(self, attrs):
        attendance = attrs.get("attendance", getattr(self.instance, "attendance", None))
        check_in = attrs.get("proposed_check_in", getattr(attendance, "check_in", None))
        check_out = attrs.get("proposed_check_out", getattr(attendance, "check_out", None))
        if check_in and check_out and check_out <= check_in:
            raise serializers.ValidationError({"proposed_check_out": "Check-out must be later than check-in."})
        if not any(key in attrs for key in ("proposed_check_in", "proposed_check_out", "proposed_notes")):
            raise serializers.ValidationError("Provide at least one proposed correction.")
        return attrs


class WorkScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkSchedule
        fields = [
            "id", "employee", "weekday", "start_time", "end_time", "timezone", "work_arrangement",
            "effective_from", "effective_to",
        ]

    def validate_timezone(self, value):
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise serializers.ValidationError("Enter a valid IANA timezone.") from exc
        return value

    def validate(self, attrs):
        employee = attrs.get("employee", getattr(self.instance, "employee", None))
        weekday = attrs.get("weekday", getattr(self.instance, "weekday", None))
        start = attrs.get("effective_from", getattr(self.instance, "effective_from", None))
        end = attrs.get("effective_to", getattr(self.instance, "effective_to", None))
        if end and start and end < start:
            raise serializers.ValidationError({"effective_to": "End date cannot be before the start date."})
        overlapping = WorkSchedule.objects.filter(employee=employee, weekday=weekday)
        if self.instance:
            overlapping = overlapping.exclude(pk=self.instance.pk)
        if start:
            overlapping = overlapping.filter(
                Q(effective_to__isnull=True) | Q(effective_to__gte=start)
            )
        if end:
            overlapping = overlapping.filter(effective_from__lte=end)
        if overlapping.exists():
            raise serializers.ValidationError("This schedule overlaps an existing schedule for that weekday.")
        return attrs


class LeaveTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeaveType
        fields = ["id", "name", "code", "is_paid", "requires_approval", "annual_allowance_days", "is_demo", "is_active"]


class LeaveRequestSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    leave_type_name = serializers.CharField(source="leave_type.name", read_only=True)
    approver_name = serializers.CharField(source="approver.display_name", read_only=True, default=None)

    class Meta:
        model = LeaveRequest
        fields = [
            "id",
            "employee",
            "employee_name",
            "leave_type",
            "leave_type_name",
            "start_date",
            "end_date",
            "days",
            "reason",
            "status",
            "approver",
            "approver_name",
            "decision_reason",
            "cancellation_reason",
            "submitted_at",
            "decided_at",
        ]
        read_only_fields = [
            "employee", "status", "approver", "decision_reason", "cancellation_reason", "submitted_at", "decided_at"
        ]

    def validate(self, attrs):
        start = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if end and start and end < start:
            raise serializers.ValidationError({"end_date": "End date must be on or after the start date."})
        days = attrs.get("days")
        if days is not None and days <= 0:
            raise serializers.ValidationError({"days": "Requested days must be greater than zero."})
        leave_type = attrs.get("leave_type")
        if leave_type and not leave_type.is_active:
            raise serializers.ValidationError({"leave_type": "This leave type is inactive."})
        if self.instance is None and start and end:
            employee = getattr(self.context.get("request").user, "employee", None)
            if employee and LeaveRequest.objects.filter(
                employee=employee,
                status__in=["pending", "approved", "cancellation_requested"],
                start_date__lte=end,
                end_date__gte=start,
            ).exists():
                raise serializers.ValidationError({"start_date": "This request overlaps another active leave request."})
        return attrs


class TaskSerializer(serializers.ModelSerializer):
    assignee_name = serializers.CharField(source="assignee.full_name", read_only=True, default=None)
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)
    comments = serializers.SerializerMethodField()
    status_history = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "assignee",
            "assignee_name",
            "created_by",
            "department",
            "department_name",
            "status",
            "priority",
            "due_date",
            "created_at",
            "completed_at",
            "comments",
            "status_history",
        ]
        read_only_fields = ["created_by", "status", "completed_at"]

    def validate(self, attrs):
        assignee = attrs.get("assignee", getattr(self.instance, "assignee", None))
        department = attrs.get("department", getattr(self.instance, "department", None))
        if assignee and department and assignee.department_id != department.pk:
            raise serializers.ValidationError({"assignee": "Assignee must belong to the task department."})
        if assignee and assignee.status == "archived":
            raise serializers.ValidationError({"assignee": "Archived employees cannot be assigned tasks."})
        return attrs

    def get_comments(self, obj):
        return TaskCommentSerializer(obj.comments.select_related("author"), many=True).data

    def get_status_history(self, obj):
        return TaskStatusHistorySerializer(obj.status_history.select_related("actor"), many=True).data


class TaskCommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.display_name", read_only=True)

    class Meta:
        model = TaskComment
        fields = ["id", "author_name", "content", "created_at"]


class TaskStatusHistorySerializer(serializers.ModelSerializer):
    actor_name = serializers.CharField(source="actor.display_name", read_only=True, default="System")

    class Meta:
        model = TaskStatusHistory
        fields = ["id", "from_status", "to_status", "actor_name", "created_at"]


class TaskCommentCreateSerializer(serializers.Serializer):
    content = serializers.CharField(max_length=4000, trim_whitespace=True)

class AssetAssignSerializer(serializers.Serializer):
    employee = serializers.PrimaryKeyRelatedField(queryset=Employee.objects.all())
    condition_out = serializers.ChoiceField(choices=AssetAssignment._meta.get_field("condition_out").choices or ["new", "good", "fair", "poor"], default="good")
    notes = serializers.CharField(required=False, allow_blank=True)


class AssetReturnSerializer(serializers.Serializer):
    condition_in = serializers.ChoiceField(choices=["new", "good", "fair", "poor"])
    notes = serializers.CharField(required=False, allow_blank=True)


class DocumentGrantCreateSerializer(serializers.Serializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.filter(is_active=True))
    expires_at = serializers.DateTimeField(required=False, allow_null=True)


class DailyReportSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)

    class Meta:
        model = DailyReport
        fields = [
            "id", "employee", "employee_name", "date", "summary", "hours_worked", "blockers",
            "status", "reviewer", "reviewed_at", "feedback", "created_at",
        ]
        read_only_fields = ["employee", "status", "reviewer", "reviewed_at", "feedback", "created_at"]

    def validate_hours_worked(self, value):
        if value < 0:
            raise serializers.ValidationError("Hours worked cannot be negative.")
        return value

    def validate(self, attrs):
        if self.instance is None:
            employee = getattr(self.context.get("request").user, "employee", None)
            report_date = attrs.get("date")
            if employee and report_date and DailyReport.objects.filter(employee=employee, date=report_date).exists():
                raise serializers.ValidationError({"date": "A report already exists for this employee and date."})
        return attrs


class DocumentVersionSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source="uploaded_by.display_name", read_only=True, default=None)

    class Meta:
        model = DocumentVersion
        fields = ["id", "document", "version", "file", "original_name", "mime_type", "size", "uploaded_by", "uploaded_by_name", "notes", "created_at"]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if data.get("file"):
            data["file"] = None  # never expose raw storage URLs
        return data


class DocumentSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source="owner.display_name", read_only=True, default=None)
    employee_name = serializers.CharField(source="employee.full_name", read_only=True, default=None)
    versions = DocumentVersionSerializer(many=True, read_only=True)

    class Meta:
        model = Document
        fields = [
            "id",
            "title",
            "category",
            "classification",
            "employee",
            "employee_name",
            "owner",
            "owner_name",
            "current_version",
            "versions",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["owner"]


class DocumentUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
    notes = serializers.CharField(required=False, allow_blank=True)


class AssetAssignmentSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    asset_name = serializers.CharField(source="asset.name", read_only=True)

    class Meta:
        model = AssetAssignment
        fields = ["id", "asset", "asset_name", "employee", "employee_name", "assigned_at", "returned_at", "condition_out", "condition_in", "notes"]


class AssetSerializer(serializers.ModelSerializer):
    current_holder = serializers.SerializerMethodField()
    assignments = serializers.SerializerMethodField()

    class Meta:
        model = Asset
        fields = [
            "id",
            "name",
            "category",
            "serial_number",
            "status",
            "condition",
            "purchase_date",
            "notes",
            "current_holder",
            "assignments",
            "created_at",
        ]
        read_only_fields = ["status", "created_at"]

    def get_current_holder(self, obj):
        assignment = obj.assignments.filter(returned_at__isnull=True).select_related("employee").first()
        if not assignment:
            return None
        from platform_ops.scoping import may_view_employee

        user = self.context.get("request").user if self.context.get("request") else None
        return assignment.employee.full_name if user and may_view_employee(user, assignment.employee) else None

    def get_assignments(self, obj):
        from platform_ops.scoping import employee_scope

        user = self.context.get("request").user if self.context.get("request") else None
        employee_ids = employee_scope(user, Employee.objects.all()).values("pk") if user else []
        assignments = obj.assignments.filter(employee_id__in=employee_ids).select_related("employee")
        return AssetAssignmentSerializer(assignments, many=True, context=self.context).data
