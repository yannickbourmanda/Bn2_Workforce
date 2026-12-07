from rest_framework.permissions import BasePermission, SAFE_METHODS


class HasPermissionCode(BasePermission):
    """Require a named prototype permission code on the authenticated user."""

    message = "You do not have permission to perform this action."

    def has_permission(self, request, view):
        code = getattr(view, "permission_code", None)
        if not code:
            return request.user and request.user.is_authenticated
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS and getattr(view, "read_permission_code", None):
            return request.user.has_perm_code(view.read_permission_code)
        return request.user.has_perm_code(code) or (
            getattr(view, "write_permission_code", None)
            and request.user.has_perm_code(view.write_permission_code)
        )


class IsSelfOrHasPermission(BasePermission):
    message = "You may only access your own record."

    def has_object_permission(self, request, view, obj):
        code = getattr(view, "permission_code", None)
        if code and request.user.has_perm_code(code):
            return True
        return getattr(obj, "user_id", None) == request.user.id
