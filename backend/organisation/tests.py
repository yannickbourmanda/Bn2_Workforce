from datetime import date

from django.test import TestCase
from rest_framework.test import APIClient

from config.testing import WorkforceTestData
from .models import Department, Team, TeamMembership


class OrganisationApiTests(WorkforceTestData, TestCase):
    def setUp(self):
        self.create_organisation()
        self.admin = self.create_user("hr_manager", ["organisation.view", "organisation.manage"])
        self.client = APIClient()
        self.client.force_authenticate(self.admin)

    def test_department_hierarchy_cycle_is_rejected(self):
        child = Department.objects.create(
            organisation=self.organisation,
            name="Child",
            code="CHILD",
            parent=self.department,
        )
        response = self.client.patch(
            f"/api/v1/organisation/departments/{self.department.pk}/",
            {"parent": child.pk},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.department.refresh_from_db()
        self.assertIsNone(self.department.parent_id)

    def test_membership_cannot_cross_departments(self):
        other_department = Department.objects.create(
            organisation=self.organisation,
            name="Finance",
            code="FIN",
        )
        team = Team.objects.create(department=self.department, name="Operations A", code="OPS-A")
        employee = self.create_employee(department=other_department)
        response = self.client.post(
            "/api/v1/organisation/team-memberships/",
            {
                "team": team.pk,
                "employee": employee.pk,
                "membership_role": "member",
                "status": "active",
                "effective_from": date.today().isoformat(),
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(TeamMembership.objects.exists())

    def test_team_directory_only_serializes_in_scope_memberships(self):
        team = Team.objects.create(department=self.department, name="Operations A", code="OPS-A")
        own_user = self.create_user("employee", ["organisation.view"])
        own_employee = self.create_employee(user=own_user, number="BN2-OWN")
        other_user = self.create_user("employee", ["organisation.view"])
        other_employee = self.create_employee(user=other_user, number="BN2-OTHER")
        TeamMembership.objects.create(
            team=team,
            employee=own_employee,
            effective_from=date(2025, 1, 1),
        )
        TeamMembership.objects.create(
            team=team,
            employee=other_employee,
            effective_from=date(2025, 1, 1),
        )
        self.client.force_authenticate(own_user)
        response = self.client.get("/api/v1/organisation/teams/")
        self.assertEqual(response.status_code, 200)
        team_data = next(row for row in response.data["results"] if row["id"] == team.pk)
        self.assertEqual(len(team_data["memberships"]), 1)
        self.assertEqual(team_data["memberships"][0]["employee"], own_employee.pk)
