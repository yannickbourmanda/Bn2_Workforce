import json

from django.db import transaction
from django.db.models import Count, Q
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from employees.models import Employee
from operations.models import LeaveRequest
from recruitment.models import JobOpening

from .audit import record_audit
from .models import ApprovalDecision, ApprovalRequest, AuditEvent, Notification
from .permissions import HasPermissionCode
from .scoping import employee_scope


class AuditEventSerializer(serializers.ModelSerializer):
    actor_name = serializers.CharField(source="actor.display_name", read_only=True, default="System")

    class Meta:
        model = AuditEvent
        fields = ["id", "actor_name", "action", "entity_type", "entity_id", "summary", "metadata", "created_at"]


class AuditEventViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AuditEventSerializer
    permission_classes = [HasPermissionCode]
    permission_code = "audit.view"

    def get_queryset(self):
        events = AuditEvent.objects.select_related("actor")
        role = self.request.user.role_code
        if role == "hr_manager":
            return events
        if role in {"super_admin", "it_admin"}:
            return events.filter(
                Q(action__startswith="auth.")
                | Q(action__startswith="user.")
                | Q(action__startswith="settings.")
                | Q(action__startswith="profile.")
            )
        return events.none()


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "title", "message", "link", "is_read", "created_at"]
        read_only_fields = ["title", "message", "link", "created_at"]


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [HasPermissionCode]
    permission_code = "dashboard.view"

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=True, methods=["post"], url_path="mark-read")
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        if not notification.is_read:
            notification.is_read = True
            notification.save(update_fields=["is_read"])
        return Response(self.get_serializer(notification).data)

    @action(detail=False, methods=["post"], url_path="mark-all-read")
    def mark_all_read(self, request):
        self.get_queryset().filter(is_read=False).update(is_read=True)
        return Response({"marked_read": True})


class ApprovalDecisionSerializer(serializers.ModelSerializer):
    decision_maker_name = serializers.CharField(source="decision_maker.display_name", read_only=True)

    class Meta:
        model = ApprovalDecision
        fields = ["id", "decision_maker_name", "decision", "reason", "decided_at"]


class ApprovalRequestSerializer(serializers.ModelSerializer):
    requester_name = serializers.CharField(source="requester.display_name", read_only=True)
    decisions = ApprovalDecisionSerializer(many=True, read_only=True)

    class Meta:
        model = ApprovalRequest
        fields = [
            "id", "request_type", "requester", "requester_name", "subject_type", "subject_id",
            "status", "context", "submitted_at", "decisions",
        ]
        read_only_fields = ["requester", "status", "submitted_at"]

    def validate_context(self, value):
        if len(json.dumps(value)) > 5000:
            raise serializers.ValidationError("Approval context must not exceed 5 KB.")
        return value


class ApprovalRequestViewSet(viewsets.ModelViewSet):
    serializer_class = ApprovalRequestSerializer
    permission_classes = [HasPermissionCode]
    permission_code = "approvals.decide"
    http_method_names = ["get", "post", "head", "options"]

    def get_permissions(self):
        if self.action in {"create", "cancel", "list", "retrieve"}:
            return [IsAuthenticated()]
        return super().get_permissions()

    def get_queryset(self):
        requests = ApprovalRequest.objects.select_related("requester").prefetch_related(
            "decisions__decision_maker"
        )
        if self.request.user.has_perm_code("approvals.decide"):
            return requests
        return requests.filter(requester=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        approval = serializer.save(requester=request.user)
        record_audit(request, "approval.submit", f"Submitted approval request {approval.request_type}", approval)
        return Response(self.get_serializer(approval).data, status=status.HTTP_201_CREATED)

    def destroy(self, request, *args, **kwargs):
        return Response({"detail": "Approval history cannot be deleted."}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

    @action(detail=True, methods=["post"])
    def decide(self, request, pk=None):
        approval = self.get_object()
        if approval.requester_id == request.user.pk:
            return Response({"detail": "You cannot decide your own approval request."}, status=403)
        if approval.status != "pending":
            return Response({"detail": "Only pending approval requests can be decided."}, status=409)
        decision = request.data.get("decision")
        if decision not in {"approved", "rejected"}:
            return Response({"decision": "Choose approved or rejected."}, status=400)
        reason = request.data.get("reason", "")
        if decision == "rejected" and not str(reason).strip():
            return Response({"reason": "A reason is required when rejecting an approval."}, status=400)
        with transaction.atomic():
            approval = ApprovalRequest.objects.select_for_update().get(pk=approval.pk)
            if approval.status != "pending":
                return Response({"detail": "Only pending approval requests can be decided."}, status=409)
            ApprovalDecision.objects.create(
                request=approval,
                decision_maker=request.user,
                decision=decision,
                reason=reason,
            )
            approval.status = decision
            approval.save(update_fields=["status"])
        record_audit(request, f"approval.{decision}", f"{decision.title()} approval request", approval)
        Notification.objects.create(
            user=approval.requester,
            title="Approval request decided",
            message=decision.title(),
            link=f"/approvals/{approval.pk}",
        )
        return Response(self.get_serializer(approval).data)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def cancel(self, request, pk=None):
        approval = self.get_object()
        if approval.requester_id != request.user.pk:
            return Response({"detail": "Only the requester can cancel this approval."}, status=403)
        if approval.status != "pending":
            return Response({"detail": "Only pending approval requests can be cancelled."}, status=409)
        approval.status = "cancelled"
        approval.save(update_fields=["status"])
        record_audit(request, "approval.cancel", "Cancelled approval request", approval)
        return Response(self.get_serializer(approval).data)


def _visible_audit_events(user):
    events = AuditEvent.objects.all()
    if user.role_code == "hr_manager":
        return events
    if user.role_code in {"super_admin", "it_admin"}:
        return events.filter(
            Q(action__startswith="auth.")
            | Q(action__startswith="user.")
            | Q(action__startswith="settings.")
            | Q(action__startswith="profile.")
        )
    return events.none()


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard(request):
    employees = employee_scope(request.user, Employee.objects.all()).exclude(status="archived")
    employee_ids = employees.values("pk")
    visible_employees = employees
    payload = {
        "prototype": True,
        "employee_count": visible_employees.count(),
        "status_distribution": [
            {"status": row["status"], "count": row["count"]}
            for row in visible_employees.values("status").annotate(count=Count("id")).order_by("status")
        ],
        "department_distribution": [
            {"department": row["department__name"], "count": row["count"]}
            for row in visible_employees.values("department__name").annotate(count=Count("id")).order_by("department__name")
        ],
        "open_roles": JobOpening.objects.filter(status="open").count()
        if request.user.has_perm_code("recruitment.view")
        else 0,
        "pending_leave": LeaveRequest.objects.filter(employee_id__in=employee_ids, status="pending").count()
        if request.user.has_perm_code("leave.view")
        else 0,
        "departments": visible_employees.values("department_id").distinct().count(),
        "recent_activity": list(
            _visible_audit_events(request.user).values("id", "action", "summary", "created_at")[:8]
        ),
    }
    return Response(payload)
