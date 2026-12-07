import uuid
from pathlib import Path

from django.conf import settings
from django.db import models


def document_upload_path(instance, filename):
    suffix = Path(filename).suffix.lower()
    return f"documents/{instance.document_id or 'unfiled'}/{uuid.uuid4().hex}{suffix}"


class LeaveType(models.Model):
    """Configurable demo leave type. No statutory entitlement is implied."""

    name = models.CharField(max_length=80)
    code = models.CharField(max_length=20, unique=True)
    is_paid = models.BooleanField(default=True)
    requires_approval = models.BooleanField(default=True)
    annual_allowance_days = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    is_demo = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class OnboardingCase(models.Model):
    STATUS_CHOICES = [("draft", "Draft"), ("in_progress", "In progress"), ("completed", "Completed"), ("cancelled", "Cancelled")]
    employee = models.ForeignKey("employees.Employee", on_delete=models.PROTECT, related_name="onboarding_cases")
    start_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="in_progress")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="onboarding_owned")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def progress(self):
        tasks = self.tasks.all()
        total = tasks.count()
        if not total:
            return 0
        return round(tasks.filter(status="done").count() * 100 / total)

    def __str__(self):
        return f"Onboarding — {self.employee}"


class OnboardingTask(models.Model):
    STATUS_CHOICES = [("pending", "Pending"), ("in_progress", "In progress"), ("done", "Done"), ("blocked", "Blocked")]
    case = models.ForeignKey(OnboardingCase, on_delete=models.CASCADE, related_name="tasks")
    title = models.CharField(max_length=160)
    category = models.CharField(max_length=60, default="general")
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="onboarding_tasks")
    due_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    required_document = models.BooleanField(default=False)
    document = models.ForeignKey(
        "operations.Document", on_delete=models.PROTECT, null=True, blank=True, related_name="onboarding_tasks"
    )
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["due_date", "id"]

    def __str__(self):
        return self.title


class OffboardingCase(models.Model):
    STATUS_CHOICES = [("draft", "Draft"), ("in_progress", "In progress"), ("completed", "Completed"), ("cancelled", "Cancelled")]
    employee = models.ForeignKey("employees.Employee", on_delete=models.PROTECT, related_name="offboarding_cases")
    last_day = models.DateField()
    reason = models.CharField(max_length=160, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="in_progress")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="offboarding_owned")
    access_revoked = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def progress(self):
        tasks = self.tasks.all()
        total = tasks.count()
        if not total:
            return 0
        return round(tasks.filter(status="done").count() * 100 / total)

    def __str__(self):
        return f"Offboarding — {self.employee}"


class OffboardingTask(models.Model):
    STATUS_CHOICES = [("pending", "Pending"), ("in_progress", "In progress"), ("done", "Done")]
    case = models.ForeignKey(OffboardingCase, on_delete=models.CASCADE, related_name="tasks")
    title = models.CharField(max_length=160)
    category = models.CharField(max_length=60, default="general")
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="offboarding_tasks")
    due_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["due_date", "id"]

    def __str__(self):
        return self.title


class AttendanceRecord(models.Model):
    ARRANGEMENT_CHOICES = [("office", "Office"), ("remote", "Remote"), ("hybrid", "Hybrid")]
    STATUS_CHOICES = [("present", "Present"), ("late", "Late"), ("absent", "Absent"), ("excused", "Excused")]

    employee = models.ForeignKey("employees.Employee", on_delete=models.PROTECT, related_name="attendance_records")
    date = models.DateField()
    check_in = models.DateTimeField(null=True, blank=True)
    check_out = models.DateTimeField(null=True, blank=True)
    work_arrangement = models.CharField(max_length=20, choices=ARRANGEMENT_CHOICES, default="office")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="present")
    notes = models.CharField(max_length=240, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]
        constraints = [
            models.UniqueConstraint(fields=["employee", "date"], name="uniq_attendance_day"),
            models.UniqueConstraint(
                fields=["employee"],
                condition=models.Q(check_in__isnull=False, check_out__isnull=True),
                name="uniq_open_attendance_session",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(check_in__isnull=True)
                    | models.Q(check_out__isnull=True)
                    | models.Q(check_out__gt=models.F("check_in"))
                ),
                name="attendance_checkout_after_checkin",
            ),
        ]

    def __str__(self):
        return f"{self.employee} — {self.date}"

    @property
    def worked_minutes(self):
        if not self.check_in or not self.check_out:
            return None
        break_minutes = sum((b.end - b.start).total_seconds() // 60 for b in self.breaks.all() if b.start and b.end)
        return max(0, int((self.check_out - self.check_in).total_seconds() // 60 - break_minutes))


class BreakRecord(models.Model):
    attendance = models.ForeignKey(AttendanceRecord, on_delete=models.PROTECT, related_name="breaks")
    start = models.DateTimeField()
    end = models.DateTimeField(null=True, blank=True)
    break_type = models.CharField(max_length=40, default="lunch")

    class Meta:
        ordering = ["start"]
        constraints = [
            models.UniqueConstraint(
                fields=["attendance"], condition=models.Q(end__isnull=True), name="uniq_open_attendance_break"
            ),
            models.CheckConstraint(
                condition=models.Q(end__isnull=True) | models.Q(end__gt=models.F("start")),
                name="attendance_break_end_after_start",
            ),
        ]

    def __str__(self):
        return f"Break for {self.attendance}"


class AttendanceCorrection(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("cancelled", "Cancelled"),
    ]

    attendance = models.ForeignKey(AttendanceRecord, on_delete=models.PROTECT, related_name="corrections")
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="attendance_corrections"
    )
    proposed_check_in = models.DateTimeField(null=True, blank=True)
    proposed_check_out = models.DateTimeField(null=True, blank=True)
    proposed_notes = models.CharField(max_length=240, blank=True)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_attendance_corrections"
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    decision_reason = models.TextField(blank=True)
    original_values = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class WorkSchedule(models.Model):
    ARRANGEMENT_CHOICES = AttendanceRecord.ARRANGEMENT_CHOICES

    employee = models.ForeignKey("employees.Employee", on_delete=models.PROTECT, related_name="work_schedules")
    weekday = models.PositiveSmallIntegerField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    timezone = models.CharField(max_length=60, default="UTC")
    work_arrangement = models.CharField(max_length=20, choices=ARRANGEMENT_CHOICES, default="office")
    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["employee_id", "weekday", "effective_from"]
        constraints = [
            models.CheckConstraint(condition=models.Q(weekday__gte=0, weekday__lte=6), name="schedule_weekday_range"),
            models.CheckConstraint(
                condition=models.Q(effective_to__isnull=True) | models.Q(effective_to__gte=models.F("effective_from")),
                name="schedule_end_after_start",
            ),
        ]


class LeaveRequest(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("cancellation_requested", "Cancellation requested"),
        ("cancelled", "Cancelled"),
    ]

    employee = models.ForeignKey("employees.Employee", on_delete=models.PROTECT, related_name="leave_requests")
    leave_type = models.ForeignKey(LeaveType, on_delete=models.PROTECT, related_name="requests")
    start_date = models.DateField()
    end_date = models.DateField()
    days = models.DecimalField(max_digits=5, decimal_places=1)
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="pending")
    approver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="leave_decisions")
    decision_reason = models.TextField(blank=True)
    cancellation_reason = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    decided_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-submitted_at"]
        constraints = [
            models.CheckConstraint(condition=models.Q(end_date__gte=models.F("start_date")), name="leave_end_after_start")
        ]

    def __str__(self):
        return f"{self.employee} — {self.leave_type}"


class Task(models.Model):
    STATUS_CHOICES = [
        ("todo", "To do"),
        ("in_progress", "In progress"),
        ("blocked", "Blocked"),
        ("review", "In review"),
        ("done", "Done"),
        ("cancelled", "Cancelled"),
    ]
    PRIORITY_CHOICES = [("low", "Low"), ("medium", "Medium"), ("high", "High")]

    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    assignee = models.ForeignKey("employees.Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="tasks")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_tasks")
    department = models.ForeignKey("organisation.Department", on_delete=models.SET_NULL, null=True, blank=True, related_name="tasks")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="todo")
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default="medium")
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["status", "due_date", "-created_at"]

    def __str__(self):
        return self.title


class TaskStatusHistory(models.Model):
    task = models.ForeignKey(Task, on_delete=models.PROTECT, related_name="status_history")
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="task_status_changes"
    )
    from_status = models.CharField(max_length=20)
    to_status = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class TaskComment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.PROTECT, related_name="comments")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="task_comments")
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]


class DailyReport(models.Model):
    STATUS_CHOICES = [("draft", "Draft"), ("submitted", "Submitted"), ("reviewed", "Reviewed"), ("rejected", "Changes requested")]

    employee = models.ForeignKey("employees.Employee", on_delete=models.PROTECT, related_name="daily_reports")
    date = models.DateField()
    summary = models.TextField()
    hours_worked = models.DecimalField(max_digits=4, decimal_places=1, default=0)
    blockers = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_daily_reports"
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    feedback = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]
        constraints = [models.UniqueConstraint(fields=["employee", "date"], name="uniq_daily_report")]

    def __str__(self):
        return f"Daily report — {self.employee} — {self.date}"


class Document(models.Model):
    CLASSIFICATION_CHOICES = [("internal", "Internal"), ("confidential", "Confidential"), ("highly_confidential", "Highly confidential")]

    title = models.CharField(max_length=180)
    category = models.CharField(max_length=60, default="general")
    classification = models.CharField(max_length=30, choices=CLASSIFICATION_CHOICES, default="internal")
    employee = models.ForeignKey("employees.Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="documents")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="owned_documents")
    current_version = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return self.title


class DocumentVersion(models.Model):
    document = models.ForeignKey(Document, on_delete=models.PROTECT, related_name="versions")
    version = models.PositiveIntegerField(default=1)
    file = models.FileField(upload_to=document_upload_path)
    original_name = models.CharField(max_length=240, blank=True)
    mime_type = models.CharField(max_length=120, blank=True)
    size = models.PositiveIntegerField(default=0)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="uploaded_versions")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version"]
        constraints = [models.UniqueConstraint(fields=["document", "version"], name="uniq_document_version")]

    def __str__(self):
        return f"{self.document} v{self.version}"


class DocumentAccessGrant(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="access_grants")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="document_grants")
    granted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="granted_document_access")
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["document", "user"], name="uniq_document_grant")]


class Asset(models.Model):
    STATUS_CHOICES = [("available", "Available"), ("assigned", "Assigned"), ("maintenance", "Maintenance"), ("retired", "Retired")]
    CONDITION_CHOICES = [("new", "New"), ("good", "Good"), ("fair", "Fair"), ("poor", "Poor")]

    name = models.CharField(max_length=140)
    category = models.CharField(max_length=60, default="general")
    serial_number = models.CharField(max_length=80, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="available")
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default="good")
    purchase_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.serial_number})"


class AssetAssignment(models.Model):
    asset = models.ForeignKey(Asset, on_delete=models.PROTECT, related_name="assignments")
    employee = models.ForeignKey("employees.Employee", on_delete=models.PROTECT, related_name="asset_assignments")
    assigned_at = models.DateTimeField(auto_now_add=True)
    returned_at = models.DateTimeField(null=True, blank=True)
    condition_out = models.CharField(max_length=20, default="good")
    condition_in = models.CharField(max_length=20, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-assigned_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["asset"], condition=models.Q(returned_at__isnull=True), name="uniq_active_asset_assignment"
            ),
            models.CheckConstraint(
                condition=models.Q(returned_at__isnull=True) | models.Q(returned_at__gte=models.F("assigned_at")),
                name="asset_return_after_assignment",
            ),
        ]

    def __str__(self):
        return f"{self.asset} → {self.employee}"
