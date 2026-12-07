from rest_framework.routers import DefaultRouter

from .views import DepartmentViewSet, OrganisationViewSet, TeamMembershipViewSet, TeamViewSet

router = DefaultRouter()
router.register("organisations", OrganisationViewSet, basename="organisation")
router.register("departments", DepartmentViewSet, basename="department")
router.register("teams", TeamViewSet, basename="team")
router.register("team-memberships", TeamMembershipViewSet, basename="team-membership")

urlpatterns = router.urls
