from django.conf import settings
from django.db import models


class Employee(models.Model):
    STATUS_CHOICES = [
        ("active", "Active"),
        ("onboarding", "Onboarding"),
        ("on_leave", "On leave"),
        ("offboarding", "Offboarding"),
        ("archived", "Archived"),
    ]
    TYPE_CHOICES = [
        ("permanent", "Permanent"),
        ("fixed_term", "Fixed term"),
        ("part_time", "Part time"),
        ("intern", "Intern"),
        ("contractor", "Contractor"),
    ]
    ARRANGEMENT_CHOICES = [("office", "Office"), ("remote", "Remote"), ("hybrid", "Hybrid")]

    organisation = models.ForeignKey("organisation.Organisation", on_delete=models.PROTECT, related_name="employees")
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="employee"
    )
    employee_number = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    preferred_name = models.CharField(max_length=80, blank=True)
    work_email = models.EmailField(unique=True)
    personal_email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.CharField(max_length=240, blank=True)
    emergency_contact_name = models.CharField(max_length=120, blank=True)
    emergency_contact_phone = models.CharField(max_length=40, blank=True)

    job_title = models.CharField(max_length=120)
    department = models.ForeignKey(
        "organisation.Department", on_delete=models.PROTECT, related_name="employees"
    )
    manager = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="direct_reports")
    employment_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="permanent")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    work_arrangement = models.CharField(max_length=20, choices=ARRANGEMENT_CHOICES, default="hybrid")
    location = models.CharField(max_length=120, blank=True)
    hire_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return self.full_name

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def display_name(self):
        return self.preferred_name or self.first_name

    @property
    def initials(self):
        return f"{self.first_name[:1]}{self.last_name[:1]}".upper()

    @property
    def current_team(self):
        membership = (
            self.team_memberships.filter(status="active")
            .select_related("team")
            .order_by("-membership_role", "-effective_from")
            .first()
        )
        return membership.team if membership else None


class Employment(models.Model):
    """Effective-dated employment history; records are retained, never deleted."""

    employee = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name="employments")
    job_title = models.CharField(max_length=120)
    department = models.ForeignKey("organisation.Department", on_delete=models.PROTECT, related_name="employments")
    employment_type = models.CharField(max_length=20, choices=Employee.TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=Employee.STATUS_CHOICES, default="active")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    manager = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="managed_employments")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-start_date"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(end_date__isnull=True) | models.Q(end_date__gte=models.F("start_date")),
                name="employment_end_after_start",
            )
        ]

    def __str__(self):
        return f"{self.employee} — {self.job_title}"
