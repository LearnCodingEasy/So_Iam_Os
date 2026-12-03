from rest_framework.routers import DefaultRouter
from ideas.api.views import IdeaViewSet

router = DefaultRouter()
router.register(r"", IdeaViewSet, basename="idea")
urlpatterns = router.urls
