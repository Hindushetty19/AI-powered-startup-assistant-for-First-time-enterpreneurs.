from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from . import scoring
from .models import BusinessIdea
from .serializers import (
    BusinessIdeaListSerializer,
    BusinessIdeaSerializer,
    CustomIdeaCreateSerializer,
    MatchRequestSerializer,
    ViabilityRequestSerializer,
)


class BusinessIdeaViewSet(viewsets.ReadOnlyModelViewSet):
    """
    GET /api/ideas/                -> list (supports ?category=&search=)
    GET /api/ideas/<id>/           -> full detail
    POST /api/ideas/match/         -> ranked ideas for the user's inputs
    POST /api/ideas/<id>/viability/-> viability score for one idea
    POST /api/ideas/custom/        -> save an AI-synthesized custom idea
    """
    queryset = BusinessIdea.objects.filter(is_custom=False)
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        if self.action == 'list':
            return BusinessIdeaListSerializer
        return BusinessIdeaSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        category = self.request.query_params.get('category')
        if category and category != 'All':
            qs = qs.filter(category__icontains=category)
        search = self.request.query_params.get('search')
        if search:
            qs = qs.filter(name__icontains=search)
        return qs

    @action(detail=False, methods=['post'])
    def match(self, request):
        """Port of the frontend's scoreIdeas(): ranks all ideas (optionally
        filtered by category) against the user's skills/interests/budget/location."""
        req = MatchRequestSerializer(data=request.data)
        req.is_valid(raise_exception=True)
        data = req.validated_data

        qs = BusinessIdea.objects.filter(is_custom=False)
        if data['category'] and data['category'] != 'All':
            qs = qs.filter(category__icontains=data['category'])

        ranked = scoring.rank_ideas(
            qs, skills=data['skills'], interests=data['interests'],
            budget_raw=data['budget'], location=data['location'],
        )[:data['limit']]

        results = [
            {'idea': BusinessIdeaListSerializer(idea).data, 'matchScore': score}
            for idea, score in ranked
        ]
        return Response({'results': results})

    @action(detail=True, methods=['post'])
    def viability(self, request, pk=None):
        """Port of the frontend's computeViability()."""
        idea = self.get_object()
        req = ViabilityRequestSerializer(data=request.data)
        req.is_valid(raise_exception=True)
        result = scoring.compute_viability(
            idea, budget_raw=req.validated_data['budget'], location=req.validated_data['location']
        )
        return Response(result)

    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def custom(self, request):
        """Persist an AI-synthesized idea that isn't part of the seed list."""
        serializer = CustomIdeaCreateSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        idea = serializer.save()
        return Response(BusinessIdeaSerializer(idea).data, status=status.HTTP_201_CREATED)
