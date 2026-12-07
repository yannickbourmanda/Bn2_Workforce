from rest_framework.routers import DefaultRouter

from .views import (
    AssetViewSet,
    AttendanceViewSet,
    AttendanceCorrectionViewSet,
    DailyReportViewSet,
    DocumentViewSet,
    LeaveRequestViewSet,
    LeaveTypeViewSet,
    OffboardingViewSet,
    OnboardingViewSet,
    TaskViewSet,
    WorkScheduleViewSet,
)

router = DefaultRouter()
router.register("onboarding", OnboardingViewSet, basename="onboarding")
router.register("offboarding", OffboardingViewSet, basename="offboarding")
router.register("attendance", AttendanceViewSet, basename="attendance")
router.register("attendance-corrections", AttendanceCorrectionViewSet, basename="attendance-correction")
router.register("work-schedules", WorkScheduleViewSet, basename="work-schedule")
router.register("leave-types", LeaveTypeViewSet, basename="leave-type")
router.register("leave-requests", LeaveRequestViewSet, basename="leave-request")
router.register("tasks", TaskViewSet, basename="task")
router.register("daily-reports", DailyReportViewSet, basename="daily-report")
router.register("assets", AssetViewSet, basename="asset")
router.register("documents", DocumentViewSet, basename="document")

urlpatterns = router.urls

public_router = DefaultRouter()
public_router.register("onboarding", OnboardingViewSet, basename="public-onboarding")
public_router.register("offboarding", OffboardingViewSet, basename="public-offboarding")
public_router.register("attendance", AttendanceViewSet, basename="public-attendance")
public_router.register("attendance-corrections", AttendanceCorrectionViewSet, basename="public-attendance-correction")
public_router.register("work-schedules", WorkScheduleViewSet, basename="public-work-schedule")
public_router.register("leave-types", LeaveTypeViewSet, basename="public-leave-type")
public_router.register("leave", LeaveRequestViewSet, basename="public-leave")
public_router.register("tasks", TaskViewSet, basename="public-task")
public_router.register("daily-reports", DailyReportViewSet, basename="public-daily-report")
public_router.register("assets", AssetViewSet, basename="public-asset")
public_router.register("documents", DocumentViewSet, basename="public-document")

public_urlpatterns = public_router.urls
