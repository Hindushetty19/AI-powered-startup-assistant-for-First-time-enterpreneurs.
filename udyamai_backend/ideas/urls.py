from rest_framework.routers import DefaultRouter

from .views import BusinessIdeaViewSet

router = DefaultRouter()
router.register('', BusinessIdeaViewSet, basename='idea')

urlpatterns = router.urls
