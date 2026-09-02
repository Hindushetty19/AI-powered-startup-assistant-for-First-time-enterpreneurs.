from rest_framework import serializers

from ideas.serializers import BusinessIdeaListSerializer
from ideas.models import BusinessIdea

from .models import Venture


class VentureSerializer(serializers.ModelSerializer):
    idea_detail = BusinessIdeaListSerializer(source='idea', read_only=True)
    idea = serializers.PrimaryKeyRelatedField(
        queryset=BusinessIdea.objects.all(), required=False, allow_null=True
    )
    category = serializers.SerializerMethodField()

    class Meta:
        model = Venture
        fields = [
            'id', 'title', 'category', 'idea', 'idea_detail',
            'inputs', 'calc', 'roadmap_done', 'viability',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_category(self, obj):
        return obj.idea.category if obj.idea else obj.inputs.get('category', '')

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class RoadmapUpdateSerializer(serializers.Serializer):
    """PATCH payload for toggling a single roadmap checklist item,
    e.g. { "step_key": "0-1", "done": true }"""
    step_key = serializers.CharField()
    done = serializers.BooleanField()
