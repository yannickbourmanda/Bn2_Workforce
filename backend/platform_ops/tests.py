import json

from django.test import TestCase
from rest_framework.test import APIClient

from config.testing import WorkforceTestData
from .models import AuditEvent


class HealthEndpointTests(TestCase):
    def test_health_endpoint_is_available_without_authentication(self):
        response = APIClient().get("/api/v1/health")
        self.assertEqual(response.status_code, 200)
        payload = json.loads(response.content)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["service"], "bn2-workforce-prototype")


class AuditIntegrityApiTests(WorkforceTestData, TestCase):
    def setUp(self):
        self.auditor = self.create_user("hr_manager", ["audit.view"])
        self.employee = self.create_user("employee", ["dashboard.view"])
        self.event = AuditEvent.objects.create(
            actor=self.auditor,
            action="user.create",
            summary="Fictional audit fixture",
        )
        self.auditor_client = APIClient()
        self.auditor_client.force_authenticate(self.auditor)
        self.employee_client = APIClient()
        self.employee_client.force_authenticate(self.employee)

    def test_audit_api_is_permission_gated_and_read_only(self):
        path = f"/api/v1/audit/{self.event.pk}/"
        self.assertEqual(self.employee_client.get("/api/v1/audit/").status_code, 403)
        self.assertEqual(self.auditor_client.get(path).status_code, 200)
        self.assertEqual(self.auditor_client.patch(path, {"summary": "Changed"}, format="json").status_code, 405)
        self.assertEqual(self.auditor_client.delete(path).status_code, 405)

    def test_audit_model_rejects_update_and_delete(self):
        self.event.summary = "Changed"
        with self.assertRaisesMessage(ValueError, "append-only"):
            self.event.save()
        with self.assertRaisesMessage(ValueError, "cannot be deleted"):
            self.event.delete()
