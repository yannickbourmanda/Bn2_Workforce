from rest_framework.routers import DefaultRouter

from django.urls import path

from .views import ApprovalRequestViewSet, AuditEventViewSet, NotificationViewSet, dashboard

router = DefaultRouter()
router.register("audit", AuditEventViewSet, basename="audit")
router.register("notifications", NotificationViewSet, basename="notification")
router.register("approvals", ApprovalRequestViewSet, basename="approval")

urlpatterns = router.urls
urlpatterns += [path("dashboard", dashboard, name="dashboard")]

public_router = DefaultRouter()
public_router.register("audit", AuditEventViewSet, basename="public-audit")
public_router.register("notifications", NotificationViewSet, basename="public-notification")
public_router.register("approvals", ApprovalRequestViewSet, basename="public-approval")

public_urlpatterns = public_router.urls
public_urlpatterns += [path("dashboard", dashboard, name="public-dashboard")]
