from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from platform_ops.audit import record_audit
from platform_ops.permissions import HasPermissionCode
from platform_ops.scoping import employee_scope

from employees.models import Employee
from .models import Department, Organisation, Team, TeamMembership
from .serializers import (
    DepartmentSerializer,
    MembershipWriteSerializer,
    OrganisationSerializer,
    TeamMembershipSerializer,
    TeamSerializer,
)


class OrganisationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Organisation.objects.all()
    serializer_class = OrganisationSerializer
    permission_classes = [IsAuthenticated, HasPermissionCode]
    permission_code = "organisation.view"


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.select_related("manager", "parent").all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated, HasPermissionCode]
    read_permission_code = "organisation.view"
    write_permission_code = "organisation.manage"
    permission_code = "organisation.manage"

    def perform_create(self, serializer):
        department = serializer.save()
        record_audit(self.request, "department.create", f"Created department {department.name}", department)

    def perform_update(self, serializer):
        department = serializer.save()
        record_audit(self.request, "department.update", f"Updated department {department.name}", department)

    def destroy(self, request, *args, **kwargs):
        return Response({"detail": "Department records cannot be deleted."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)


class TeamViewSet(viewsets.ModelViewSet):
    queryset = Team.objects.select_related("department").prefetch_related("memberships__employee").all()
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated, HasPermissionCode]
    read_permission_code = "organisation.view"
    write_permission_code = "organisation.manage"
    permission_code = "organisation.manage"

    def perform_create(self, serializer):
        team = serializer.save()
        record_audit(self.request, "team.create", f"Created team {team.name}", team)

    def perform_update(self, serializer):
        team = serializer.save()
        record_audit(self.request, "team.update", f"Updated team {team.name}", team)

    def destroy(self, request, *args, **kwargs):
        return Response({"detail": "Team records cannot be deleted."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)


class TeamMembershipViewSet(viewsets.ModelViewSet):
    queryset = TeamMembership.objects.select_related("team", "employee").all()
    serializer_class = TeamMembershipSerializer
    permission_classes = [IsAuthenticated, HasPermissionCode]
    read_permission_code = "organisation.view"
    write_permission_code = "organisation.manage"
    permission_code = "organisation.manage"

    def destroy(self, request, *args, **kwargs):
        return Response(
            {"detail": "End memberships to preserve assignment history."},
            status=status.HTTP_405_METHOD_NOT_ALLOWED,
        )

    def get_queryset(self):
        employee_ids = employee_scope(self.request.user, Employee.objects.all()).values("pk")
        return TeamMembership.objects.select_related("team", "employee", "team__department").filter(
            employee_id__in=employee_ids
        )

    def get_serializer_class(self):
        if self.action in {"create", "update", "partial_update"}:
            return MembershipWriteSerializer
        return TeamMembershipSerializer

    def perform_create(self, serializer):
        membership = serializer.save()
        record_audit(
            self.request,
            "team.membership_create",
            f"Added {membership.employee} to {membership.team}",
            membership.team,
        )

    def perform_update(self, serializer):
        membership = serializer.save()
        record_audit(
            self.request,
            "team.membership_update",
            f"Updated membership of {membership.employee} in {membership.team}",
            membership.team,
        )

    @action(detail=True, methods=["post"], url_path="end")
    def end_membership(self, request, pk=None):
        membership = self.get_object()
        membership.status = "ended"
        from django.utils import timezone

        membership.effective_to = timezone.localdate()
        membership.save(update_fields=["status", "effective_to"])
        record_audit(request, "team.membership_end", f"Ended membership of {membership.employee}", membership.team)
        return Response(TeamMembershipSerializer(membership).data)
