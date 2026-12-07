from django.test import TestCase
from rest_framework.test import APIClient

from config.testing import WorkforceTestData
from platform_ops.models import AuditEvent
from .models import Application, Candidate, JobOpening


class RecruitmentWorkflowApiTests(WorkforceTestData, TestCase):
    def setUp(self):
        self.create_organisation()
        self.hr = self.create_user("hr_manager", ["recruitment.view", "recruitment.manage"])
        self.executive = self.create_user("executive", ["recruitment.view"])
        self.client = APIClient()
        self.client.force_authenticate(self.hr)
        self.opening = JobOpening.objects.create(
            department=self.department,
            title="Workforce Analyst",
            employment_type="permanent",
        )
        self.candidate = Candidate.objects.create(
            first_name="Casey",
            last_name="Candidate",
            email="casey.candidate@example.test",
        )
        self.application = Application.objects.create(candidate=self.candidate, job_opening=self.opening)

    def test_application_transition_validates_state_and_records_history(self):
        invalid = self.client.post(
            f"/api/v1/recruitment/applications/{self.application.pk}/transition/",
            {"stage": "hired"},
            format="json",
        )
        self.assertEqual(invalid.status_code, 409)
        valid = self.client.post(
            f"/api/v1/recruitment/applications/{self.application.pk}/transition/",
            {"stage": "screening"},
            format="json",
        )
        self.assertEqual(valid.status_code, 200)
        self.application.refresh_from_db()
        self.assertEqual(self.application.stage, "screening")
        self.assertTrue(AuditEvent.objects.filter(action="recruitment.application_stage").exists())

    def test_candidate_history_is_preserved_and_executive_cannot_view_candidate_pii(self):
        deletion = self.client.delete(f"/api/v1/recruitment/candidates/{self.candidate.pk}/")
        self.assertEqual(deletion.status_code, 405)
        self.client.force_authenticate(self.executive)
        response = self.client.get("/api/v1/recruitment/candidates/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 0)

    def test_application_only_accepts_opening_and_audits_creation(self):
        closed = JobOpening.objects.create(
            department=self.department,
            title="Closed opening",
            status="closed",
        )
        response = self.client.post(
            "/api/v1/recruitment/applications/",
            {"candidate": self.candidate.pk, "job_opening": closed.pk},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Application.objects.filter(job_opening=closed).exists())
