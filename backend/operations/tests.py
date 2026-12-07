from datetime import date, datetime, timedelta, timezone
from tempfile import TemporaryDirectory
import time

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from config.testing import WorkforceTestData
from operations.models import (
    Asset,
    AssetAssignment,
    AttendanceCorrection,
    AttendanceRecord,
    DailyReport,
    Document,
    LeaveRequest,
    LeaveType,
    OffboardingCase,
    OnboardingCase,
    Task,
    WorkSchedule,
)
from platform_ops.models import ApprovalDecision, ApprovalRequest, Notification


class OperationsWorkflowApiTests(WorkforceTestData, TestCase):
    @classmethod
    def setUpClass(cls):
        cls.media_directory = TemporaryDirectory()
        cls.media_settings = override_settings(MEDIA_ROOT=cls.media_directory.name)
        cls.media_settings.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls.media_settings.disable()
        cls.media_directory.cleanup()

    def setUp(self):
        self.create_organisation()
        self.hr = self.create_user(
            "hr_manager",
            [
                "onboarding.view", "onboarding.manage", "offboarding.view", "offboarding.manage",
                "attendance.view", "attendance.manage", "leave.view", "leave.approve",
                "tasks.view", "tasks.manage", "documents.view", "documents.manage",
                "assets.view", "assets.manage", "audit.view", "approvals.decide",
            ],
        )
        self.employee_user = self.create_user(
            "employee",
            ["attendance.view", "leave.view", "tasks.view", "documents.view", "assets.view", "dashboard.view"],
        )
        self.employee = self.create_employee(user=self.employee_user, number="BN2-OPS-1")
        self.hr_client = APIClient()
        self.hr_client.force_authenticate(self.hr)
        self.employee_client = APIClient()
        self.employee_client.force_authenticate(self.employee_user)

    def test_attendance_check_in_break_check_out_and_timesheet(self):
        check_in = self.employee_client.post("/api/v1/attendance/check-in/", {}, format="json")
        self.assertEqual(check_in.status_code, 201)
        attendance_id = check_in.data["id"]
        duplicate = self.employee_client.post("/api/v1/attendance/check-in/", {}, format="json")
        self.assertEqual(duplicate.status_code, 409)

        start_break = self.employee_client.post(
            f"/api/v1/attendance/{attendance_id}/start-break/", {"break_type": "lunch"}, format="json"
        )
        self.assertEqual(start_break.status_code, 201)
        checkout_during_break = self.employee_client.post("/api/v1/attendance/check-out/", {}, format="json")
        self.assertEqual(checkout_during_break.status_code, 409)
        time.sleep(0.01)
        end_break = self.employee_client.post(f"/api/v1/attendance/{attendance_id}/end-break/", {}, format="json")
        self.assertEqual(end_break.status_code, 200)
        time.sleep(0.01)
        check_out = self.employee_client.post("/api/v1/attendance/check-out/", {}, format="json")
        self.assertEqual(check_out.status_code, 200)
        timesheet = self.employee_client.get("/api/v1/attendance/timesheets/")
        self.assertEqual(timesheet.status_code, 200)
        self.assertEqual(len(timesheet.data["entries"]), 1)

    def test_attendance_correction_requires_review_and_preserves_original_values(self):
        old_in = datetime.now(timezone.utc) - timedelta(hours=5)
        old_out = datetime.now(timezone.utc) - timedelta(hours=1)
        attendance = AttendanceRecord.objects.create(
            employee=self.employee,
            date=date.today(),
            check_in=old_in,
            check_out=old_out,
        )
        proposed_out = datetime.now(timezone.utc)
        submitted = self.employee_client.post(
            "/api/v1/operations/attendance-corrections/",
            {
                "attendance": attendance.pk,
                "proposed_check_out": proposed_out.isoformat(),
                "reason": "Correcting a missed checkout",
            },
            format="json",
        )
        self.assertEqual(submitted.status_code, 201)
        correction_id = submitted.data["id"]
        approved = self.hr_client.post(
            f"/api/v1/operations/attendance-corrections/{correction_id}/approve/",
            {"reason": "Verified"},
            format="json",
        )
        self.assertEqual(approved.status_code, 200)
        attendance.refresh_from_db()
        self.assertEqual(attendance.check_out, proposed_out)
        correction = AttendanceCorrection.objects.get(pk=correction_id)
        self.assertEqual(correction.status, "approved")
        self.assertIn("check_out", correction.original_values)

    def test_leave_submission_approval_and_cancellation(self):
        leave_type = LeaveType.objects.create(name="Personal leave", code="PERSONAL")
        submitted = self.employee_client.post(
            "/api/v1/operations/leave-requests/",
            {
                "leave_type": leave_type.pk,
                "start_date": "2026-12-10",
                "end_date": "2026-12-10",
                "days": "1.0",
                "reason": "Personal appointment",
            },
            format="json",
        )
        self.assertEqual(submitted.status_code, 201)
        leave_id = submitted.data["id"]
        approval = self.hr_client.post(
            f"/api/v1/operations/leave-requests/{leave_id}/approve/",
            {"reason": "Approved"},
            format="json",
        )
        self.assertEqual(approval.status_code, 200)
        cancellation = self.employee_client.post(
            f"/api/v1/operations/leave-requests/{leave_id}/cancel/",
            {"reason": "Plans changed"},
            format="json",
        )
        self.assertEqual(cancellation.status_code, 200)
        self.assertEqual(cancellation.data["status"], "cancellation_requested")
        final = self.hr_client.post(
            f"/api/v1/operations/leave-requests/{leave_id}/confirm-cancellation/",
            {"reason": "Confirmed"},
            format="json",
        )
        self.assertEqual(final.status_code, 200)
        self.assertEqual(LeaveRequest.objects.get(pk=leave_id).status, "cancelled")

    def test_task_transition_comment_and_daily_report_review(self):
        task_response = self.hr_client.post(
            "/api/v1/tasks/",
            {
                "title": "Prepare onboarding materials",
                "description": "Assemble the materials",
                "assignee": self.employee.pk,
                "priority": "medium",
            },
            format="json",
        )
        self.assertEqual(task_response.status_code, 201)
        task_id = task_response.data["id"]
        transition = self.employee_client.post(
            f"/api/v1/tasks/{task_id}/transition/", {"status": "in_progress"}, format="json"
        )
        self.assertEqual(transition.status_code, 200)
        invalid = self.employee_client.post(
            f"/api/v1/tasks/{task_id}/transition/", {"status": "todo"}, format="json"
        )
        self.assertEqual(invalid.status_code, 409)
        comment = self.employee_client.post(
            f"/api/v1/tasks/{task_id}/add-comment/", {"content": "Started work"}, format="json"
        )
        self.assertEqual(comment.status_code, 201)
        self.assertTrue(Task.objects.get(pk=task_id).status_history.exists())

        report = self.employee_client.post(
            "/api/v1/daily-reports/",
            {"date": "2026-12-06", "summary": "Completed the assigned work", "hours_worked": "7.5"},
            format="json",
        )
        self.assertEqual(report.status_code, 201)
        submitted = self.employee_client.post(f"/api/v1/daily-reports/{report.data['id']}/submit/", {}, format="json")
        self.assertEqual(submitted.status_code, 200)
        reviewed = self.hr_client.post(
            f"/api/v1/daily-reports/{report.data['id']}/review/",
            {"decision": "reviewed", "feedback": "Reviewed"},
            format="json",
        )
        self.assertEqual(reviewed.status_code, 200)
        self.assertEqual(DailyReport.objects.get(pk=report.data["id"]).status, "reviewed")

    def test_onboarding_required_document_and_offboarding_access_controls(self):
        onboarding = self.hr_client.post(
            "/api/v1/onboarding/",
            {"employee": self.employee.pk, "start_date": "2026-12-01", "notes": "Fictional onboarding"},
            format="json",
        )
        self.assertEqual(onboarding.status_code, 201)
        onboarding_id = onboarding.data["id"]
        self.hr_client.post(f"/api/v1/onboarding/{onboarding_id}/start/", {}, format="json")
        task_response = self.hr_client.post(
            f"/api/v1/onboarding/{onboarding_id}/add-task/",
            {"title": "Collect signed form", "required_document": True},
            format="json",
        )
        self.assertEqual(task_response.status_code, 201)
        task_id = task_response.data["tasks"][0]["id"]
        missing_doc = self.hr_client.post(
            f"/api/v1/onboarding/{onboarding_id}/complete-task/",
            {"task_id": task_id},
            format="json",
        )
        self.assertEqual(missing_doc.status_code, 409)
        document = Document.objects.create(title="Signed form", employee=self.employee, owner=self.hr)
        attached = self.hr_client.post(
            f"/api/v1/onboarding/{onboarding_id}/attach-document/",
            {"task_id": task_id, "document_id": document.pk},
            format="json",
        )
        self.assertEqual(attached.status_code, 200)
        completed_task = self.hr_client.post(
            f"/api/v1/onboarding/{onboarding_id}/complete-task/",
            {"task_id": task_id},
            format="json",
        )
        self.assertEqual(completed_task.status_code, 200)
        completed_case = self.hr_client.post(f"/api/v1/onboarding/{onboarding_id}/complete/", {}, format="json")
        self.assertEqual(completed_case.status_code, 200)
        self.assertEqual(OnboardingCase.objects.get(pk=onboarding_id).status, "completed")

        offboarding = self.hr_client.post(
            "/api/v1/offboarding/",
            {"employee": self.employee.pk, "last_day": date.today().isoformat(), "reason": "Fictional departure"},
            format="json",
        )
        self.assertEqual(offboarding.status_code, 201)
        offboarding_id = offboarding.data["id"]
        self.hr_client.post(f"/api/v1/offboarding/{offboarding_id}/start/", {}, format="json")
        task = self.hr_client.post(
            f"/api/v1/offboarding/{offboarding_id}/add-task/",
            {"title": "Return company equipment"},
            format="json",
        )
        task_id = task.data["tasks"][0]["id"]
        self.hr_client.post(
            f"/api/v1/offboarding/{offboarding_id}/complete-task/",
            {"task_id": task_id},
            format="json",
        )
        it_user = self.create_user("it_admin", ["assets.manage"])
        it_client = APIClient()
        it_client.force_authenticate(it_user)
        revoked = it_client.post(f"/api/v1/offboarding/{offboarding_id}/revoke-access/", {}, format="json")
        self.assertEqual(revoked.status_code, 200)
        completed = self.hr_client.post(f"/api/v1/offboarding/{offboarding_id}/complete/", {}, format="json")
        self.assertEqual(completed.status_code, 200)
        self.employee.refresh_from_db()
        self.assertEqual(self.employee.status, "archived")
        self.assertEqual(OffboardingCase.objects.get(pk=offboarding_id).status, "completed")

    def test_private_document_upload_download_and_asset_assignment(self):
        document_response = self.hr_client.post(
            "/api/v1/documents/",
            {"title": "Employee policy", "employee": self.employee.pk, "classification": "internal"},
            format="json",
        )
        self.assertEqual(document_response.status_code, 201)
        document_id = document_response.data["id"]
        uploaded = SimpleUploadedFile("policy.pdf", b"%PDF-1.4 fictional test", content_type="application/pdf")
        upload_response = self.hr_client.post(
            f"/api/v1/documents/{document_id}/upload-version/",
            {"file": uploaded, "notes": "Initial version"},
            format="multipart",
        )
        self.assertEqual(upload_response.status_code, 201)
        self.assertIsNone(self.hr_client.get(f"/api/v1/documents/{document_id}/").data["versions"][0]["file"])
        download = self.employee_client.get(f"/api/v1/documents/{document_id}/download/")
        self.assertEqual(download.status_code, 200)
        self.assertEqual(b"".join(download.streaming_content), b"%PDF-1.4 fictional test")
        other_user = self.create_user("employee", ["documents.view"])
        self.create_employee(user=other_user, number="BN2-OPS-2")
        other_client = APIClient()
        other_client.force_authenticate(other_user)
        self.assertEqual(other_client.get(f"/api/v1/documents/{document_id}/").status_code, 404)
        self.assertEqual(other_client.get(f"/api/v1/documents/{document_id}/download/").status_code, 404)
        invalid_file = SimpleUploadedFile("script.exe", b"no", content_type="application/octet-stream")
        rejected = self.hr_client.post(
            f"/api/v1/documents/{document_id}/upload-version/",
            {"file": invalid_file},
            format="multipart",
        )
        self.assertEqual(rejected.status_code, 400)

        asset_response = self.hr_client.post(
            "/api/v1/assets/",
            {"name": "Demo laptop", "category": "computer", "serial_number": "DEMO-SERIAL-1"},
            format="json",
        )
        self.assertEqual(asset_response.status_code, 201)
        asset_id = asset_response.data["id"]
        assignment = self.hr_client.post(
            f"/api/v1/assets/{asset_id}/assign/",
            {"employee": self.employee.pk, "condition_out": "good"},
            format="json",
        )
        self.assertEqual(assignment.status_code, 201)
        duplicate = self.hr_client.post(
            f"/api/v1/assets/{asset_id}/assign/",
            {"employee": self.employee.pk, "condition_out": "good"},
            format="json",
        )
        self.assertEqual(duplicate.status_code, 409)
        returned = self.hr_client.post(
            f"/api/v1/assets/{asset_id}/return/",
            {"condition_in": "fair"},
            format="json",
        )
        self.assertEqual(returned.status_code, 200)
        self.assertTrue(AssetAssignment.objects.filter(asset_id=asset_id, returned_at__isnull=False).exists())
        self.assertEqual(Asset.objects.get(pk=asset_id).status, "available")

    def test_schedule_overlap_is_rejected(self):
        data = {
            "employee": self.employee.pk,
            "weekday": 1,
            "start_time": "09:00:00",
            "end_time": "17:00:00",
            "timezone": "Europe/Paris",
            "work_arrangement": "hybrid",
            "effective_from": "2026-01-01",
        }
        first = self.hr_client.post("/api/v1/work-schedules/", data, format="json")
        self.assertEqual(first.status_code, 201)
        second = self.hr_client.post("/api/v1/work-schedules/", data, format="json")
        self.assertEqual(second.status_code, 400)
        self.assertEqual(WorkSchedule.objects.count(), 1)

    def test_generic_approval_decision_and_notification_are_scoped(self):
        approval = self.employee_client.post(
            "/api/v1/approvals/",
            {
                "request_type": "equipment",
                "subject_type": "Asset",
                "subject_id": "demo-asset",
                "context": {"reason": "Replacement request"},
            },
            format="json",
        )
        self.assertEqual(approval.status_code, 201)
        approval_id = approval.data["id"]
        self.assertEqual(
            self.employee_client.post(
                f"/api/v1/approvals/{approval_id}/decide/",
                {"decision": "approved"},
                format="json",
            ).status_code,
            403,
        )
        decision = self.hr_client.post(
            f"/api/v1/approvals/{approval_id}/decide/",
            {"decision": "approved", "reason": "Reviewed"},
            format="json",
        )
        self.assertEqual(decision.status_code, 200)
        self.assertEqual(ApprovalRequest.objects.get(pk=approval_id).status, "approved")
        self.assertEqual(ApprovalDecision.objects.filter(request_id=approval_id).count(), 1)
        self.assertTrue(Notification.objects.filter(user=self.employee_user, title="Approval request decided").exists())
        notifications = self.employee_client.get("/api/v1/notifications/")
        self.assertEqual(notifications.data["count"], 1)
        notification_id = notifications.data["results"][0]["id"]
        marked = self.employee_client.post(f"/api/v1/notifications/{notification_id}/mark-read/")
        self.assertEqual(marked.status_code, 200)
        self.assertTrue(marked.data["is_read"])
