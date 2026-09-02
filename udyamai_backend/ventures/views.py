from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Venture
from .serializers import RoadmapUpdateSerializer, VentureSerializer


class VentureViewSet(viewsets.ModelViewSet):
    """
    Full CRUD, always scoped to request.user, matching the frontend's
    saveCurrentVenture() / loadVenture() / deleteVenture() flows:

      GET    /api/ventures/          -> list my saved ventures
      POST   /api/ventures/          -> save current plan
      GET    /api/ventures/<id>/     -> load one
      PUT    /api/ventures/<id>/     -> replace one
      DELETE /api/ventures/<id>/     -> delete one
      PATCH  /api/ventures/<id>/roadmap/  -> toggle one roadmap checklist item
    """
    serializer_class = VentureSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Venture.objects.filter(user=self.request.user)

    @action(detail=True, methods=['patch'])
    def roadmap(self, request, pk=None):
        venture = self.get_object()
        req = RoadmapUpdateSerializer(data=request.data)
        req.is_valid(raise_exception=True)

        roadmap_done = venture.roadmap_done or {}
        roadmap_done[req.validated_data['step_key']] = req.validated_data['done']
        venture.roadmap_done = roadmap_done
        venture.save(update_fields=['roadmap_done', 'updated_at'])

        return Response(VentureSerializer(venture).data)
