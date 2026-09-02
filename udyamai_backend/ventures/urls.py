from rest_framework.routers import DefaultRouter

from .views import VentureViewSet

router = DefaultRouter()
router.register('', VentureViewSet, basename='venture')

urlpatterns = router.urls
