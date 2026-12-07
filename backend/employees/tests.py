from datetime import date

from django.test import TestCase
from rest_framework.test import APIClient

from config.testing import WorkforceTestData
from .models import Employee, Employment


class EmployeeApiTests(WorkforceTestData, TestCase):
    def setUp(self):
        self.create_organisation()
        self.hr = self.create_user(
            "hr_manager",
            ["employees.view", "employees.view_sensitive", "employees.manage"],
        )
        self.client = APIClient()
        self.client.force_authenticate(self.hr)

    def employee_payload(self, **overrides):
        data = {
            "employee_number": "BN2-TEST-100",
            "first_name": "Ari",
            "last_name": "Example",
            "work_email": "ari.example@bn2.prototype",
            "personal_email": "ari.personal@example.test",
            "job_title": "Analyst",
            "department": self.department.pk,
            "employment_type": "part_time",
            "hire_date": "2025-01-15",
            "organisation": self.organisation.pk,
        }
        data.update(overrides)
        return data

    def test_create_writes_initial_employment_history(self):
        response = self.client.post("/api/v1/employees/", self.employee_payload(), format="json")
        self.assertEqual(response.status_code, 201)
        employee = Employee.objects.get(employee_number="BN2-TEST-100")
        history = Employment.objects.get(employee=employee)
        self.assertEqual(history.job_title, "Analyst")
        self.assertEqual(history.employment_type, "part_time")

    def test_reporting_cycle_is_rejected(self):
        manager = self.create_employee(number="BN2-MGR-1")
        report = self.create_employee(number="BN2-RPT-1", manager=manager)
        response = self.client.patch(
            f"/api/v1/employees/{manager.pk}/",
            {"manager": report.pk},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        manager.refresh_from_db()
        self.assertIsNone(manager.manager_id)

    def test_status_changes_create_history_and_reject_invalid_transition(self):
        employee = self.create_employee(number="BN2-STATUS-1")
        on_leave = self.client.post(
            f"/api/v1/employees/{employee.pk}/change-status/",
            {"status": "on_leave"},
            format="json",
        )
        self.assertEqual(on_leave.status_code, 200)
        invalid = self.client.post(
            f"/api/v1/employees/{employee.pk}/change-status/",
            {"status": "archived"},
            format="json",
        )
        self.assertEqual(invalid.status_code, 409)
        employee.refresh_from_db()
        self.assertEqual(employee.status, "on_leave")
        self.assertTrue(employee.employments.filter(status="on_leave").exists())

    def test_employee_cannot_delete_historical_record_and_can_archive(self):
        employee = self.create_employee(number="BN2-ARC-1")
        delete = self.client.delete(f"/api/v1/employees/{employee.pk}/")
        self.assertEqual(delete.status_code, 405)
        archive = self.client.post(f"/api/v1/employees/{employee.pk}/archive/")
        self.assertEqual(archive.status_code, 200)
        employee.refresh_from_db()
        self.assertEqual(employee.status, "archived")
        self.assertGreaterEqual(employee.end_date, date(2026, 12, 6))

    def test_executive_cannot_view_confidential_employee_fields(self):
        employee = self.create_employee(number="BN2-SENSITIVE-1", personal_email="private@example.test")
        executive = self.create_user("executive", ["employees.view"])
        self.client.force_authenticate(executive)
        response = self.client.get(f"/api/v1/employees/{employee.pk}/")
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.data["personal_email"])
        self.assertFalse(response.data["sensitive_visible"])
