from django.db import models


class Organisation(models.Model):
    name = models.CharField(max_length=160)
    legal_name = models.CharField(max_length=200, blank=True)
    country = models.CharField(max_length=80, default="Demo Country")
    timezone = models.CharField(max_length=60, default="UTC")
    currency = models.CharField(max_length=8, default="EUR")
    is_demo = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Department(models.Model):
    organisation = models.ForeignKey(Organisation, on_delete=models.CASCADE, related_name="departments")
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=20)
    description = models.TextField(blank=True)
    parent = models.ForeignKey("self", on_delete=models.PROTECT, null=True, blank=True, related_name="children")
    manager = models.ForeignKey(
        "employees.Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="managed_departments"
    )
    status = models.CharField(max_length=20, default="active")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(fields=["organisation", "code"], name="uniq_department_code")]

    def __str__(self):
        return self.name


class Team(models.Model):
    STATUS_CHOICES = [("active", "Active"), ("archived", "Archived")]
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name="teams")
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=20)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    effective_from = models.DateField(null=True, blank=True)
    effective_to = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        constraints = [models.UniqueConstraint(fields=["department", "code"], name="uniq_team_code")]

    def __str__(self):
        return self.name

    @property
    def active_lead(self):
        return self.memberships.filter(status="active", membership_role="lead").select_related("employee").first()


class TeamMembership(models.Model):
    ROLE_CHOICES = [("member", "Member"), ("lead", "Lead"), ("deputy", "Deputy")]
    STATUS_CHOICES = [("scheduled", "Scheduled"), ("active", "Active"), ("ended", "Ended")]

    team = models.ForeignKey(Team, on_delete=models.PROTECT, related_name="memberships")
    employee = models.ForeignKey("employees.Employee", on_delete=models.PROTECT, related_name="team_memberships")
    membership_role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="member")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-effective_from"]
        constraints = [
            models.UniqueConstraint(
                fields=["team", "employee"], condition=models.Q(status="active"), name="uniq_active_team_member"
            ),
            models.UniqueConstraint(
                fields=["team"],
                condition=models.Q(status="active", membership_role="lead"),
                name="uniq_active_team_lead",
            ),
        ]

    def __str__(self):
        return f"{self.employee} in {self.team} ({self.membership_role})"
