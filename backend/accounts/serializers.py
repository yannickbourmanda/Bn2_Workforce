from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from rest_framework import serializers
from urllib.parse import urlsplit
from uuid import uuid4
from PIL import Image, UnidentifiedImageError
import warnings
import binascii
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .models import Role, User, UserPreference


class UserPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPreference
        fields = ["language", "timezone", "in_app_notifications", "email_notifications", "weekly_digest"]

    def validate_language(self, value):
        if value not in {"en", "fr", "ar", "es", "pt", "de", "zh-CN", "ha"}:
            raise serializers.ValidationError("Choose a supported language.")
        return value

    def validate_timezone(self, value):
        try:
            ZoneInfo(value)
        except (ValueError, ZoneInfoNotFoundError):
            raise serializers.ValidationError("Use a valid IANA time-zone identifier.") from None
        return value


class UserSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()
    employee_id = serializers.SerializerMethodField()
    profile_image_url = serializers.SerializerMethodField()
    preferences = UserPreferenceSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "job_title",
            "role",
            "permissions",
            "employee_id",
            "preferences",
            "is_active",
            "must_change_password",
            "profile_image_url",
        ]

    def get_role(self, obj):
        return {"code": obj.role.code, "name": obj.role.name} if obj.role_id else None

    def get_permissions(self, obj):
        return sorted(obj.permission_codes())

    def get_employee_id(self, obj):
        employee = getattr(obj, "employee", None)
        return employee.pk if employee else None

    def get_profile_image_url(self, obj):
        if obj.avatar_url:
            return obj.avatar_url
        if obj.avatar:
            return f"/auth/users/{obj.pk}/avatar"
        return None


class AvatarUploadSerializer(serializers.Serializer):
    avatar = serializers.FileField(required=False)
    avatar_url = serializers.URLField(required=False, max_length=500)

    def validate_avatar_url(self, value):
        parsed = urlsplit(value)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
            raise serializers.ValidationError("Use a public HTTP or HTTPS image URL without embedded credentials.")
        if parsed.hostname.lower() in {"localhost", "localhost.localdomain"}:
            raise serializers.ValidationError("Localhost image URLs are not accepted.")
        return value

    def validate_avatar(self, uploaded):
        if uploaded.size > 5 * 1024 * 1024:
            raise serializers.ValidationError("Image must be 5 MB or smaller.")
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                image = Image.open(uploaded)
                image_format = image.format
                width, height = image.size
                image.verify()
        except (Image.DecompressionBombError, Image.DecompressionBombWarning, OSError, UnidentifiedImageError):
            raise serializers.ValidationError("Upload a valid JPEG, PNG, or WebP image.") from None
        if image_format not in {"JPEG", "PNG", "WEBP"}:
            raise serializers.ValidationError("Upload a valid JPEG, PNG, or WebP image.")
        if width < 1 or height < 1 or width > 4096 or height > 4096:
            raise serializers.ValidationError("Image dimensions must be between 1 and 4096 pixels.")
        extension = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}[image_format]
        uploaded.seek(0)
        uploaded.name = f"{uuid4().hex}{extension}"
        return uploaded

    def validate(self, attrs):
        if ("avatar" in attrs) == ("avatar_url" in attrs):
            raise serializers.ValidationError("Provide either an image upload or an image URL.")
        return attrs


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        identifier = attrs["username"].strip()
        user = User.objects.filter(email__iexact=identifier).first()
        username = user.username if user else identifier
        authenticated = authenticate(
            request=self.context.get("request"), username=username, password=attrs["password"]
        )
        if authenticated is None:
            raise serializers.ValidationError({"detail": "Invalid credentials."})
        if not authenticated.is_active:
            raise serializers.ValidationError({"detail": "This account is disabled."})
        attrs["user"] = authenticated
        return attrs


class PasswordChangeSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)

    def validate_current_password(self, value):
        if not self.context["request"].user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate_new_password(self, value):
        validate_password(value, self.context["request"].user)
        return value


class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "job_title"]


class UserCreateSerializer(serializers.ModelSerializer):
    role_code = serializers.SlugRelatedField(
        slug_field="code", queryset=Role.objects.all(), required=False, allow_null=True, source="role"
    )

    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name", "job_title", "role_code"]

    def create(self, validated_data):
        if validated_data.get("role") is None:
            validated_data["role"] = Role.objects.filter(code="employee").first()
        user = User.objects.create_user(**validated_data)
        user.set_unusable_password()
        user.is_active = False
        user.must_change_password = True
        user.save(update_fields=["password", "is_active", "must_change_password"])
        return user


class RoleAssignmentSerializer(serializers.Serializer):
    role_code = serializers.SlugRelatedField(slug_field="code", queryset=Role.objects.all(), source="role")


class AccountActivationSerializer(serializers.Serializer):
    is_active = serializers.BooleanField()


class InvitationAcceptanceSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    password_confirm = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        try:
            user_id = force_str(urlsafe_base64_decode(attrs["uid"]))
            user = User.objects.get(pk=user_id)
        except (binascii.Error, UnicodeDecodeError, ValueError, TypeError, OverflowError, User.DoesNotExist):
            raise serializers.ValidationError({"token": "This invitation is invalid or has expired."}) from None
        if user.is_active or user.has_usable_password() or not default_token_generator.check_token(user, attrs["token"]):
            raise serializers.ValidationError({"token": "This invitation is invalid or has expired."})
        try:
            validate_password(attrs["password"], user)
        except DjangoValidationError as error:
            raise serializers.ValidationError({"password": list(error.messages)}) from None
        attrs["user"] = user
        return attrs


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetValidateSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True)
    new_password_confirm = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError({"new_password_confirm": "Passwords do not match."})
        try:
            user_id = force_str(urlsafe_base64_decode(attrs["uid"]))
            user = User.objects.get(pk=user_id)
        except (binascii.Error, UnicodeDecodeError, ValueError, TypeError, OverflowError, User.DoesNotExist):
            raise serializers.ValidationError({"token": "This password reset link is invalid or has expired."}) from None
        if not user.is_active or not default_token_generator.check_token(user, attrs["token"]):
            raise serializers.ValidationError({"token": "This password reset link is invalid or has expired."})
        try:
            validate_password(attrs["new_password"], user)
        except DjangoValidationError as error:
            raise serializers.ValidationError({"new_password": list(error.messages)}) from None
        attrs["user"] = user
        return attrs
