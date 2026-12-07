from django.contrib.auth.models import AbstractUser
from django.db import models


class Permission(models.Model):
    code = models.CharField(max_length=80, unique=True)
    name = models.CharField(max_length=120)
    category = models.CharField(max_length=60)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["category", "code"]

    def __str__(self):
        return self.code


class Role(models.Model):
    code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=80)
    description = models.TextField(blank=True)
    is_privileged = models.BooleanField(default=False)
    permissions = models.ManyToManyField(Permission, related_name="roles", blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class User(AbstractUser):
    email = models.EmailField(unique=True)
    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name="users", null=True, blank=True)
    job_title = models.CharField(max_length=120, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True)
    avatar_url = models.URLField(max_length=500, blank=True)
    must_change_password = models.BooleanField(default=False)
    is_prototype = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    REQUIRED_FIELDS = ["email"]

    @property
    def display_name(self):
        return self.get_full_name() or self.username

    @property
    def role_code(self):
        return self.role.code if self.role_id else None

    def permission_codes(self):
        if not self.role_id:
            return set()
        return set(self.role.permissions.values_list("code", flat=True))

    def has_perm_code(self, code):
        return code in self.permission_codes()

    def __str__(self):
        return self.display_name


class UserPreference(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="preferences")
    language = models.CharField(max_length=10, default="en")
    timezone = models.CharField(max_length=60, default="UTC")
    in_app_notifications = models.BooleanField(default=True)
    email_notifications = models.BooleanField(default=False)
    weekly_digest = models.BooleanField(default=False)

    def __str__(self):
        return f"Preferences for {self.user}"
