import mimetypes
import hashlib
import logging
import binascii

from django.contrib.auth import login, logout
from django.contrib.sessions.models import Session
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.tokens import default_token_generator
from django.core.files.storage import default_storage
from django.core.mail import send_mail
from django.core.cache import cache
from django.conf import settings
from django.middleware.csrf import get_token
from django.middleware.csrf import CsrfViewMiddleware
from django.shortcuts import get_object_or_404
from django.http import FileResponse
from django.utils.encoding import force_bytes
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListCreateAPIView

from platform_ops.audit import record_audit
from platform_ops.permissions import HasPermissionCode

from .models import Role, User, UserPreference
from platform_ops.scoping import may_view_employee
from .serializers import (
    LoginSerializer,
    PasswordChangeSerializer,
    PasswordResetRequestSerializer,
    PasswordResetValidateSerializer,
    PasswordResetConfirmSerializer,
    ProfileUpdateSerializer,
    AccountActivationSerializer,
    AvatarUploadSerializer,
    InvitationAcceptanceSerializer,
    RoleAssignmentSerializer,
    UserCreateSerializer,
    UserPreferenceSerializer,
    UserSerializer,
)


def invalidate_user_sessions(user, keep_session_key=None):
    session_keys = []
    for session in Session.objects.all().iterator():
        if session.session_key != keep_session_key and session.get_decoded().get("_auth_user_id") == str(user.pk):
            session_keys.append(session.session_key)
    if session_keys:
        Session.objects.filter(session_key__in=session_keys).delete()


@api_view(["GET"])
@permission_classes([AllowAny])
def csrf(request):
    return Response({"csrfToken": get_token(request)})


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        reason = CsrfViewMiddleware(lambda req: None).process_view(request, None, (), {})
        if reason:
            return Response({"detail": f"CSRF verification failed: {reason}"}, status=403)
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        login(request, user)
        record_audit(request, "auth.login", f"{user.email} signed in")
        return Response(UserSerializer(user).data)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        record_audit(request, "auth.logout", f"{request.user.email} signed out")
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        serializer = ProfileUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        record_audit(request, "profile.update", "Updated own profile")
        return Response(UserSerializer(request.user).data)


class AvatarView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [JSONParser, FormParser, MultiPartParser]

    def get(self, request, pk=None):
        target = request.user if pk is None else get_object_or_404(User, pk=pk)
        if target.pk != request.user.pk:
            employee = getattr(target, "employee", None)
            if employee is None or not may_view_employee(request.user, employee):
                raise PermissionDenied("You may not view this profile image.")
        if not target.avatar:
            raise NotFound("No uploaded profile image is available.")
        image = target.avatar.open("rb")
        response = FileResponse(image, content_type=mimetypes.guess_type(target.avatar.name)[0] or "application/octet-stream")
        response["Cache-Control"] = "private, no-store"
        response["X-Content-Type-Options"] = "nosniff"
        return response

    def post(self, request):
        serializer = AvatarUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        old_image_name = user.avatar.name if user.avatar else ""
        if "avatar" in serializer.validated_data:
            user.avatar = serializer.validated_data["avatar"]
            user.avatar_url = ""
        else:
            user.avatar = ""
            user.avatar_url = serializer.validated_data["avatar_url"]
        user.save(update_fields=["avatar", "avatar_url", "updated_at"])
        if old_image_name and old_image_name != user.avatar.name:
            default_storage.delete(old_image_name)
        record_audit(request, "profile.avatar_update", "Updated own profile image")
        return Response(UserSerializer(user).data)

    def delete(self, request):
        user = request.user
        old_image_name = user.avatar.name if user.avatar else ""
        user.avatar = ""
        user.avatar_url = ""
        user.save(update_fields=["avatar", "avatar_url", "updated_at"])
        if old_image_name:
            default_storage.delete(old_image_name)
        record_audit(request, "profile.avatar_remove", "Removed own profile image")
        return Response(UserSerializer(user).data)


class InvitationIssueView(APIView):
    permission_classes = [IsAuthenticated, HasPermissionCode]
    permission_code = "settings.manage"

    def post(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        if user.is_active or user.has_usable_password():
            return Response({"detail": "Only an inactive account without a password can be invited."}, status=409)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        record_audit(request, "account.invitation_issue", f"Issued an account invitation for {user.email}", user)
        return Response({"registration_path": f"/register?uid={uid}&token={token}"}, status=201)


class InvitationAcceptView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = InvitationAcceptanceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        user.set_password(serializer.validated_data["password"])
        user.is_active = True
        user.must_change_password = False
        user.save(update_fields=["password", "is_active", "must_change_password", "updated_at"])
        record_audit(request, "account.invitation_accept", f"Accepted account invitation for {user.email}", user)
        return Response({"message": "Account activated. Sign in with your new password."})


class PasswordChangeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = PasswordChangeSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.must_change_password = False
        request.user.save(update_fields=["password", "must_change_password"])
        invalidate_user_sessions(request.user, keep_session_key=request.session.session_key)
        update_session_auth_hash(request, request.user)
        record_audit(request, "auth.password_change", "Changed own password")
        return Response({"message": "Password updated. Sign in again on other devices."})


class PasswordResetView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        address_hash = hashlib.sha256(email.encode("utf-8")).hexdigest()
        ip = request.META.get("REMOTE_ADDR", "unknown")
        ip_hash = hashlib.sha256(ip.encode("utf-8")).hexdigest()[:24]
        key = f"password-reset:{ip_hash}:{address_hash}"
        attempts = cache.get(key, 0)
        if attempts >= 5:
            return Response({"message": "If an eligible account exists, password-reset instructions will be delivered."})
        cache.set(key, attempts + 1, timeout=60 * 60)

        user = User.objects.filter(email__iexact=email, is_active=True).first()
        if user and user.has_usable_password():
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            frontend_url = getattr(settings, "PASSWORD_RESET_FRONTEND_URL", "http://127.0.0.1:3000/reset-password")
            reset_url = f"{frontend_url}?uid={uid}&token={token}"
            try:
                send_mail(
                    "BN2 Workforce password reset",
                    f"Use this link to reset your password: {reset_url}\n\nThis link is time-limited and can be used once.",
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                    fail_silently=False,
                )
            except Exception:
                logging.getLogger(__name__).exception("Password reset email delivery failed")
        return Response({"message": "If an eligible account exists, password-reset instructions will be delivered."})


class PasswordResetValidateView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user_id = force_str(urlsafe_base64_decode(serializer.validated_data["uid"]))
            user = User.objects.get(pk=user_id)
        except (binascii.Error, UnicodeDecodeError, ValueError, TypeError, OverflowError, User.DoesNotExist):
            raise NotFound("This password reset link is invalid or has expired.")
        if not user.is_active or not default_token_generator.check_token(user, serializer.validated_data["token"]):
            raise NotFound("This password reset link is invalid or has expired.")
        return Response({"valid": True})


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        user.set_password(serializer.validated_data["new_password"])
        user.must_change_password = False
        user.save(update_fields=["password", "must_change_password", "updated_at"])
        invalidate_user_sessions(user)
        record_audit(request, "auth.password_reset", f"Reset password for {user.email}")
        return Response({"message": "Password updated. Sign in with your new password."})


class PreferenceView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request):
        prefs, _ = UserPreference.objects.get_or_create(user=request.user)
        serializer = UserPreferenceSerializer(prefs, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class UserListView(ListCreateAPIView):
    permission_classes = [IsAuthenticated, HasPermissionCode]
    permission_code = "settings.manage"

    def get_queryset(self):
        return User.objects.select_related("role").order_by("first_name", "last_name")

    def get_serializer_class(self):
        return UserSerializer if self.request.method == "GET" else UserCreateSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        role = serializer.validated_data.get("role")
        if role and request.user.role_code == "it_admin" and role.code not in {
            "employee", "intern", "department_manager", "team_leader"
        }:
            return Response({"role_code": "IT may assign only employee and manager roles."}, status=403)
        if role and role.is_privileged and request.user.role_code != "super_admin":
            return Response({"role_code": "Only a Super Administrator may assign a privileged role."}, status=403)
        if role and request.user.role_code not in {"super_admin", "it_admin"}:
            return Response({"detail": "Only platform administrators may assign roles."}, status=403)
        user = serializer.save()
        UserPreference.objects.get_or_create(user=user)
        record_audit(request, "user.create", f"Created user {user.email}")
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class UserRoleAssignmentView(APIView):
    permission_classes = [IsAuthenticated, HasPermissionCode]
    permission_code = "settings.manage"

    def post(self, request, pk):
        try:
            target = User.objects.select_related("role").get(pk=pk)
        except User.DoesNotExist:
            return Response({"detail": "User not found."}, status=404)
        if target.pk == request.user.pk:
            return Response({"detail": "You cannot assign a role to your own account."}, status=403)
        if target.role and target.role.is_privileged and request.user.role_code != "super_admin":
            return Response({"detail": "Only a Super Administrator may change a privileged account."}, status=403)
        serializer = RoleAssignmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        role = serializer.validated_data["role"]
        if request.user.role_code == "it_admin" and role.code not in {
            "employee", "intern", "department_manager", "team_leader"
        }:
            return Response({"role_code": "IT may assign only employee and manager roles."}, status=403)
        if role.is_privileged and request.user.role_code != "super_admin":
            return Response({"role_code": "Only a Super Administrator may assign a privileged role."}, status=403)
        previous = target.role.code if target.role_id else None
        target.role = role
        target.save(update_fields=["role", "updated_at"])
        record_audit(
            request,
            "user.role_assignment",
            f"Changed role for {target.email}",
            target,
            {"previous_role": previous, "new_role": role.code},
        )
        return Response(UserSerializer(target).data)


class UserActivationView(APIView):
    permission_classes = [IsAuthenticated, HasPermissionCode]
    permission_code = "settings.manage"

    def post(self, request, pk):
        try:
            target = User.objects.select_related("role").get(pk=pk)
        except User.DoesNotExist:
            return Response({"detail": "User not found."}, status=404)
        serializer = AccountActivationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        is_active = serializer.validated_data["is_active"]
        if target.pk == request.user.pk and not is_active:
            return Response({"detail": "You cannot deactivate your own account."}, status=403)
        if target.role and target.role.is_privileged and request.user.role_code != "super_admin":
            return Response({"detail": "Only a Super Administrator may change a privileged account."}, status=403)
        if target.role_code == "super_admin" and not is_active:
            active_super_admins = User.objects.filter(role__code="super_admin", is_active=True).count()
            if active_super_admins <= 1:
                return Response({"detail": "At least one active Super Administrator must remain."}, status=409)
        target.is_active = is_active
        target.save(update_fields=["is_active", "updated_at"])
        if not is_active:
            invalidate_user_sessions(target)
        record_audit(request, "user.activation", f"{'Activated' if is_active else 'Deactivated'} {target.email}", target)
        return Response(UserSerializer(target).data)


class RoleListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        roles = Role.objects.prefetch_related("permissions").order_by("name")
        return Response(
            [
                {
                    "code": role.code,
                    "name": role.name,
                    "description": role.description,
                    "is_privileged": role.is_privileged,
                    "permissions": sorted(role.permissions.values_list("code", flat=True)),
                }
                for role in roles
            ]
        )
