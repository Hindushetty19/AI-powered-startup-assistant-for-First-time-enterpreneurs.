from rest_framework import serializers

from .models import BusinessIdea


class BusinessIdeaSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessIdea
        fields = [
            'id', 'slug', 'name', 'category', 'icon', 'tags',
            'min_budget', 'max_budget', 'demand', 'competition',
            'unit_selling_price', 'unit_cost', 'default_monthly_fixed', 'default_daily_units',
            'description', 'target_customers', 'products',
            'marketing', 'resources', 'budget_split', 'risks', 'swot',
            'is_custom', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class BusinessIdeaListSerializer(serializers.ModelSerializer):
    """Lighter payload for list views / match results — leaves out the
    long text fields the frontend only needs on the detail screen."""
    class Meta:
        model = BusinessIdea
        fields = [
            'id', 'slug', 'name', 'category', 'icon', 'tags',
            'min_budget', 'max_budget', 'demand', 'competition', 'is_custom',
        ]


class MatchRequestSerializer(serializers.Serializer):
    skills = serializers.CharField(required=False, allow_blank=True, default='')
    interests = serializers.CharField(required=False, allow_blank=True, default='')
    budget = serializers.CharField(required=False, allow_blank=True, default='')
    location = serializers.CharField(required=False, allow_blank=True, default='')
    category = serializers.CharField(required=False, allow_blank=True, default='All')
    limit = serializers.IntegerField(required=False, default=12, min_value=1, max_value=50)


class ViabilityRequestSerializer(serializers.Serializer):
    budget = serializers.CharField(required=False, allow_blank=True, default='')
    location = serializers.CharField(required=False, allow_blank=True, default='')


class CustomIdeaCreateSerializer(serializers.ModelSerializer):
    """Used when the AI/user synthesizes a brand-new idea outside the seed
    list (frontend's `state.selectedIdea.isCustom = true` path)."""
    class Meta:
        model = BusinessIdea
        fields = [
            'name', 'category', 'icon', 'tags',
            'min_budget', 'max_budget', 'demand', 'competition',
            'unit_selling_price', 'unit_cost', 'default_monthly_fixed', 'default_daily_units',
            'description', 'target_customers', 'products',
            'marketing', 'resources', 'budget_split', 'risks', 'swot',
        ]

    def create(self, validated_data):
        import uuid
        validated_data['slug'] = f"custom_{uuid.uuid4().hex[:10]}"
        validated_data['is_custom'] = True
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)
