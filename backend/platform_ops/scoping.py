"""Server-side row scoping for employee data.

Frontend route hiding is not security. Every employee-facing queryset passes
through these helpers so that a Super Administrator, IT Administrator, manager,
leader, employee, and intern see only what their prototype role permits.
"""
from django.db.models import Q

FULL_EMPLOYEE_ACCESS_ROLES = {"hr_manager", "executive"}
DEPARTMENT_SCOPED_ROLES = {"department_manager"}
TEAM_SCOPED_ROLES = {"team_leader"}


def own_employee(user):
    return getattr(user, "employee", None)


def employee_scope(user, queryset):
    role = getattr(user, "role_code", None)
    if role in FULL_EMPLOYEE_ACCESS_ROLES:
        return queryset
    mine = own_employee(user)
    if role in DEPARTMENT_SCOPED_ROLES and mine is not None:
        return queryset.filter(Q(department_id=mine.department_id) | Q(pk=mine.pk))
    if role in TEAM_SCOPED_ROLES and mine is not None:
        team_ids = mine.team_memberships.filter(status="active").values_list("team_id", flat=True)
        return queryset.filter(Q(team_memberships__team_id__in=team_ids) | Q(pk=mine.pk)).distinct()
    if mine is not None:
        return queryset.filter(pk=mine.pk)
    return queryset.none()


def may_view_employee(user, employee):
    return employee_scope(user, employee.__class__.objects.filter(pk=employee.pk)).exists()


def may_view_sensitive(user, employee):
    role = getattr(user, "role_code", None)
    if role == "hr_manager":
        return True
    mine = own_employee(user)
    return mine is not None and mine.pk == employee.pk
