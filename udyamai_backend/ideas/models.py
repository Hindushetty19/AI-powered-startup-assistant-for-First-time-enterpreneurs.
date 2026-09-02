from django.conf import settings
from django.db import models


class BusinessIdea(models.Model):
    """
    One entry from the frontend's hard-coded `IDEAS` array, now backed by
    MySQL instead of being baked into index.html. Run `manage.py seed_ideas`
    to load the 18 starter ideas that were extracted from the original file.
    """
    slug = models.SlugField(max_length=60, unique=True, help_text="Matches the old JS `id` field, e.g. 'tuition'.")
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=100, db_index=True)
    icon = models.CharField(max_length=60, blank=True, help_text="Font Awesome class, e.g. 'fa-graduation-cap'.")
    tags = models.JSONField(default=list, blank=True)

    min_budget = models.PositiveIntegerField()
    max_budget = models.PositiveIntegerField()
    demand = models.PositiveSmallIntegerField(help_text='0-100 demand score')
    competition = models.PositiveSmallIntegerField(help_text='0-100 competition score')

    unit_selling_price = models.DecimalField(max_digits=10, decimal_places=2)
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2)
    default_monthly_fixed = models.DecimalField(max_digits=12, decimal_places=2)
    default_daily_units = models.PositiveIntegerField()

    description = models.TextField()
    target_customers = models.TextField()
    products = models.TextField()

    marketing = models.JSONField(default=list, blank=True)
    resources = models.JSONField(default=list, blank=True)
    budget_split = models.JSONField(default=dict, blank=True, help_text='{"label": pct_share, ...}')
    risks = models.JSONField(default=list, blank=True, help_text='[{"r": risk, "s": severity, "m": mitigation}, ...]')
    swot = models.JSONField(default=dict, blank=True, help_text='{"strengths": [...], "weaknesses": [...], ...}')

    # True for ideas synthesized by a user's custom prompt rather than the
    # curated seed list (frontend's `idea.isCustom` flag).
    is_custom = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='custom_ideas',
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['category', 'name']

    def __str__(self):
        return self.name
