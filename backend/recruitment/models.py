from django.conf import settings
from django.db import models


class JobOpening(models.Model):
    STATUS_CHOICES = [("open", "Open"), ("on_hold", "On hold"), ("closed", "Closed")]
    department = models.ForeignKey("organisation.Department", on_delete=models.PROTECT, related_name="job_openings")
    title = models.CharField(max_length=140)
    location = models.CharField(max_length=120, blank=True)
    employment_type = models.CharField(max_length=20, default="permanent")
    openings = models.PositiveSmallIntegerField(default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="open")
    description = models.TextField(blank=True)
    hiring_manager = models.ForeignKey(
        "employees.Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="open_roles"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Candidate(models.Model):
    STATUS_CHOICES = [
        ("new", "New"),
        ("screening", "Screening"),
        ("interview", "Interview"),
        ("offer", "Offer"),
        ("hired", "Hired"),
        ("rejected", "Rejected"),
        ("withdrawn", "Withdrawn"),
    ]
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=40, blank=True)
    source = models.CharField(max_length=80, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Application(models.Model):
    STAGE_CHOICES = [
        ("applied", "Applied"),
        ("screening", "Screening"),
        ("interview", "Interview"),
        ("offer", "Offer"),
        ("hired", "Hired"),
        ("rejected", "Rejected"),
    ]
    candidate = models.ForeignKey(Candidate, on_delete=models.PROTECT, related_name="applications")
    job_opening = models.ForeignKey(JobOpening, on_delete=models.PROTECT, related_name="applications")
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default="applied")
    status = models.CharField(max_length=20, default="active")
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-applied_at"]
        constraints = [models.UniqueConstraint(fields=["candidate", "job_opening"], name="uniq_candidate_opening")]

    def __str__(self):
        return f"{self.candidate} → {self.job_opening}"


class Interview(models.Model):
    MODE_CHOICES = [("video", "Video"), ("phone", "Phone"), ("onsite", "Onsite")]
    STATUS_CHOICES = [("scheduled", "Scheduled"), ("completed", "Completed"), ("cancelled", "Cancelled")]

    application = models.ForeignKey(Application, on_delete=models.PROTECT, related_name="interviews")
    scheduled_at = models.DateTimeField()
    interviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="interviews"
    )
    mode = models.CharField(max_length=20, choices=MODE_CHOICES, default="video")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="scheduled")
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["scheduled_at"]

    def __str__(self):
        return f"Interview for {self.application}"
