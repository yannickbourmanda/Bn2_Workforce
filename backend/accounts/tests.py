from unittest.mock import patch
from io import BytesIO
import tempfile
from urllib.parse import parse_qs, urlsplit

from django.contrib.sessions.models import Session
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core import mail
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from rest_framework.test import APIClient
from PIL import Image

from config.testing import WorkforceTestData
from .models import Role, User, UserPreference


class AuthenticationApiTests(TestCase):
    def setUp(self):
        self.role = Role.objects.create(code="employee", name="Employee")
        self.user = User.objects.create_user(
            username="employee@bn2.prototype",
            email="employee@bn2.prototype",
            password="Prototype!2026",
            role=self.role,
            first_name="Erin",
            last_name="Employee",
        )
        UserPreference.objects.create(user=self.user)
        self.client = APIClient()

    def test_login_and_me_session(self):
        login = self.client.post(
            "/api/v1/auth/login",
            {"username": "employee@bn2.prototype", "password": "Prototype!2026"},
            format="json",
        )
        self.assertEqual(login.status_code, 200)
        me = self.client.get("/api/v1/auth/me")
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data["email"], "employee@bn2.prototype")

    def test_me_requires_authentication(self):
        response = self.client.get("/api/v1/auth/me")
        self.assertEqual(response.status_code, 403)

    def test_invalid_login_is_rejected(self):
        response = self.client.post(
            "/api/v1/auth/login",
            {"username": "employee@bn2.prototype", "password": "not-the-password"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["message"], "Invalid credentials.")

    def test_logout_invalidates_the_current_session(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get("/api/v1/auth/me").status_code, 200)

        logout = self.client.post("/api/v1/auth/logout")

        self.assertEqual(logout.status_code, 204)
        self.assertEqual(self.client.get("/api/v1/auth/me").status_code, 403)

    def test_password_change_updates_credentials_and_keeps_current_session(self):
        self.client.force_login(self.user)
        self.client.get("/api/v1/auth/me")

        response = self.client.post(
            "/api/v1/auth/password/change",
            {
                "current_password": "Prototype!2026",
                "new_password": "BN2ChangedPassword!2026",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("BN2ChangedPassword!2026"))
        self.assertEqual(self.client.get("/api/v1/auth/me").status_code, 200)

    def test_password_reset_does_not_fabricate_delivery(self):
        response = self.client.post(
            "/api/v1/auth/password/reset",
            {"email": "employee@bn2.prototype"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("If an eligible account exists", response.data["message"])

    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
        PASSWORD_RESET_TIMEOUT=3600,
    )
    def test_password_reset_validates_changes_password_once_and_invalidates_reuse(self):
        request = self.client.post(
            "/api/v1/auth/password/reset",
            {"email": self.user.email},
            format="json",
        )
        self.assertEqual(request.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)

        separate_client = APIClient()
        separate_client.force_login(self.user)
        separate_client.get("/api/v1/auth/me")

        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)
        valid = self.client.post(
            "/api/v1/auth/password/reset/validate",
            {"uid": uid, "token": token},
            format="json",
        )
        self.assertEqual(valid.status_code, 200)
        self.assertTrue(valid.data["valid"])

        confirm = self.client.post(
            "/api/v1/auth/password/reset/confirm",
            {
                "uid": uid,
                "token": token,
                "new_password": "ResetPassword!2026",
                "new_password_confirm": "ResetPassword!2026",
            },
            format="json",
        )
        self.assertEqual(confirm.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("ResetPassword!2026"))
        self.assertEqual(separate_client.get("/api/v1/auth/me").status_code, 403)

        reuse = self.client.post(
            "/api/v1/auth/password/reset/confirm",
            {
                "uid": uid,
                "token": token,
                "new_password": "AnotherResetPass!2026",
                "new_password_confirm": "AnotherResetPass!2026",
            },
            format="json",
        )
        self.assertEqual(reuse.status_code, 400)

    def test_password_reset_rejects_malformed_token(self):
        response = self.client.post(
            "/api/v1/auth/password/reset/validate",
            {"uid": "!!!", "token": "invalid"},
            format="json",
        )
        self.assertEqual(response.status_code, 404)

    @override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
    def test_password_reset_enumeration_response_is_consistent(self):
        known = self.client.post(
            "/api/v1/auth/password/reset",
            {"email": self.user.email},
            format="json",
        )
        unknown = self.client.post(
            "/api/v1/auth/password/reset",
            {"email": "unknown.account@bn2.prototype"},
            format="json",
        )
        self.assertEqual(known.status_code, 200)
        self.assertEqual(unknown.status_code, 200)
        self.assertEqual(known.data["message"], unknown.data["message"])


class AccountAdministrationApiTests(WorkforceTestData, TestCase):
    def setUp(self):
        self.admin = self.create_user("it_admin", ["settings.manage", "assets.manage"])
        self.employee = self.create_user("employee", [])
        self.client = APIClient()
        self.client.force_authenticate(self.admin)

    def test_it_admin_cannot_assign_hr_manager_role(self):
        Role.objects.get_or_create(
            code="hr_manager",
            defaults={"name": "HR Manager", "is_privileged": False},
        )
        response = self.client.post(
            f"/api/v1/auth/users/{self.employee.pk}/role",
            {"role_code": "hr_manager"},
            format="json",
        )
        self.assertEqual(response.status_code, 403)
        self.employee.refresh_from_db()
        self.assertEqual(self.employee.role_code, "employee")

    def test_user_created_by_it_is_inactive_and_role_is_limited(self):
        response = self.client.post(
            "/api/v1/auth/users",
            {
                "username": "new.person@bn2.prototype",
                "email": "new.person@bn2.prototype",
                "first_name": "New",
                "last_name": "Person",
                "role_code": "employee",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        created = User.objects.get(email="new.person@bn2.prototype")
        self.assertFalse(created.is_active)
        self.assertFalse(created.has_usable_password())
        self.assertTrue(created.must_change_password)

    def test_only_super_admin_can_activate_privileged_account(self):
        super_admin_role, _ = Role.objects.get_or_create(
            code="super_admin",
            defaults={"name": "Super Administrator", "is_privileged": True},
        )
        target = User.objects.create_user(
            username="platform.admin@bn2.prototype",
            email="platform.admin@bn2.prototype",
            password="TestPassword!2026",
            role=super_admin_role,
            is_active=False,
        )
        response = self.client.post(
            f"/api/v1/auth/users/{target.pk}/activation",
            {"is_active": True},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_deactivation_invalidates_existing_sessions(self):
        separate_client = APIClient()
        separate_client.force_login(self.employee)
        separate_client.get("/api/v1/auth/me")
        session_key = separate_client.cookies["sessionid"].value
        self.assertTrue(Session.objects.filter(session_key=session_key).exists())
        response = self.client.post(
            f"/api/v1/auth/users/{self.employee.pk}/activation",
            {"is_active": False},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Session.objects.filter(session_key=session_key).exists())

    def test_login_requires_csrf_token_when_checks_are_enabled(self):
        user = User.objects.create_user(
            username="csrf.user@bn2.prototype",
            email="csrf.user@bn2.prototype",
            password="TestPassword!2026",
        )
        client = APIClient(enforce_csrf_checks=True)
        missing_token = client.post(
            "/api/v1/auth/login",
            {"username": user.email, "password": "TestPassword!2026"},
            format="json",
        )
        self.assertEqual(missing_token.status_code, 403)

        csrf_response = client.get("/api/v1/auth/csrf")
        token = csrf_response.data["csrfToken"]
        login = client.post(
            "/api/v1/auth/login",
            {"username": user.email, "password": "TestPassword!2026"},
            format="json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(login.status_code, 200)


class DemoSeedSafetyTests(TestCase):
    @override_settings(DEBUG=True)
    @patch.dict("os.environ", {"BN2_DEMO_PASSWORD": ""})
    def test_seed_requires_an_explicit_local_password(self):
        with self.assertRaisesMessage(CommandError, "Set BN2_DEMO_PASSWORD"):
            call_command("seed_demo")


class AccountInvitationApiTests(WorkforceTestData, TestCase):
    def setUp(self):
        self.admin = self.create_user("it_admin", ["settings.manage"])
        self.employee_role, _ = Role.objects.get_or_create(
            code="employee",
            defaults={"name": "Employee"},
        )
        self.invited = User.objects.create_user(
            username="invited.person@bn2.prototype",
            email="invited.person@bn2.prototype",
            first_name="Invited",
            last_name="Person",
            role=self.employee_role,
            is_active=False,
        )
        self.invited.set_unusable_password()
        self.invited.save(update_fields=["password"])
        self.client = APIClient()
        self.client.force_authenticate(self.admin)

    def test_invitation_activates_inactive_account_once(self):
        issue = self.client.post(f"/api/v1/auth/users/{self.invited.pk}/invitation", format="json")
        self.assertEqual(issue.status_code, 201)
        query = parse_qs(urlsplit(issue.data["registration_path"]).query)
        acceptance = self.client.post(
            "/api/v1/auth/invitations/accept",
            {
            "uid": query["uid"][0],
            "token": query["token"][0],
            "password": "SecureInvitePass!2026",
            "password_confirm": "SecureInvitePass!2026",
            },
            format="json",
        )
        self.assertEqual(acceptance.status_code, 200)
        self.invited.refresh_from_db()
        self.assertTrue(self.invited.is_active)
        self.assertTrue(self.invited.check_password("SecureInvitePass!2026"))
        self.assertEqual(self.invited.role.code, "employee")

        replay = self.client.post(
            "/api/v1/auth/invitations/accept",
            {
            "uid": query["uid"][0],
            "token": query["token"][0],
            "password": "AnotherSecurePass!2026",
            "password_confirm": "AnotherSecurePass!2026",
            },
            format="json",
        )
        self.assertEqual(replay.status_code, 400)

    def test_new_account_defaults_to_employee_role(self):
        response = self.client.post(
            "/api/v1/auth/users",
            {
            "username": "default.role@bn2.prototype",
            "email": "default.role@bn2.prototype",
            "first_name": "Default",
            "last_name": "Role",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        account = User.objects.get(email="default.role@bn2.prototype")
        self.assertEqual(account.role.code, "employee")
        self.assertFalse(account.is_active)

    @patch.dict("os.environ", {"BN2_DEMO_PASSWORD": "Local-only-test-password"})
    def test_seed_is_disabled_when_debug_is_off(self):
        with override_settings(DEBUG=False):
            with self.assertRaisesMessage(CommandError, "only be seeded when DJANGO_DEBUG is enabled"):
                call_command("seed_demo")

    def test_invitation_rejects_malformed_uid(self):
        response = self.client.post(
            "/api/v1/auth/invitations/accept",
            {
                "uid": "!!!",
                "token": "invalid",
                "password": "SecureInvitePass!2026",
                "password_confirm": "SecureInvitePass!2026",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)


class AvatarAndPreferenceApiTests(WorkforceTestData, TestCase):
    def setUp(self):
        self.user = self.create_user("employee", [])
        UserPreference.objects.create(user=self.user)
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    @staticmethod
    def png_upload():
        buffer = BytesIO()
        Image.new("RGB", (4, 4), color="blue").save(buffer, format="PNG")
        return SimpleUploadedFile("avatar.png", buffer.getvalue(), content_type="image/png")

    def test_avatar_upload_is_validated_served_privately_and_removed(self):
        with tempfile.TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            uploaded = self.client.post(
                "/api/v1/auth/avatar",
                {"avatar": self.png_upload()},
                format="multipart",
            )
            self.assertEqual(uploaded.status_code, 200)
            self.assertIn(f"/auth/users/{self.user.pk}/avatar", uploaded.data["profile_image_url"])

            response = self.client.get("/api/v1/auth/avatar")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response["X-Content-Type-Options"], "nosniff")
            self.assertTrue(b"".join(response.streaming_content).startswith(b"\x89PNG"))

            removed = self.client.delete("/api/v1/auth/avatar")
            self.assertEqual(removed.status_code, 200)
            self.assertIsNone(removed.data["profile_image_url"])
            self.assertEqual(self.client.get("/api/v1/auth/avatar").status_code, 404)

    def test_avatar_upload_rejects_invalid_bytes_and_url_schemes(self):
        invalid_file = SimpleUploadedFile("avatar.png", b"not an image", content_type="image/png")
        invalid_upload = self.client.post(
            "/api/v1/auth/avatar",
            {"avatar": invalid_file},
            format="multipart",
        )
        self.assertEqual(invalid_upload.status_code, 400)

        invalid_url = self.client.post(
            "/api/v1/auth/avatar",
            {"avatar_url": "javascript:alert(1)"},
            format="json",
        )
        self.assertEqual(invalid_url.status_code, 400)

    def test_avatar_is_not_visible_outside_employee_scope(self):
        other_user = self.create_user("employee", [])
        response = self.client.get(f"/api/v1/auth/users/{other_user.pk}/avatar")
        self.assertEqual(response.status_code, 403)

    def test_preferences_reject_unknown_locale_and_timezone(self):
        unknown_locale = self.client.patch(
            "/api/v1/auth/preferences",
            {"language": "xx"},
            format="json",
        )
        self.assertEqual(unknown_locale.status_code, 400)

        unknown_timezone = self.client.patch(
            "/api/v1/auth/preferences",
            {"timezone": "Not/A_Timezone"},
            format="json",
        )
        self.assertEqual(unknown_timezone.status_code, 400)
