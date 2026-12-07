from rest_framework.routers import DefaultRouter

from .views import ApplicationViewSet, CandidateViewSet, InterviewViewSet, JobOpeningViewSet

router = DefaultRouter()
router.register("job-openings", JobOpeningViewSet, basename="job-opening")
router.register("candidates", CandidateViewSet, basename="candidate")
router.register("applications", ApplicationViewSet, basename="application")
router.register("interviews", InterviewViewSet, basename="interview")

urlpatterns = router.urls
