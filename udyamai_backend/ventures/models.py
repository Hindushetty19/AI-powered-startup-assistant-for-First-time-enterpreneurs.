from django.conf import settings
from django.db import models

from ideas.models import BusinessIdea


class Venture(models.Model):
    """
    A user's saved business plan — the backend counterpart of the objects
    pushed into `state.user.savedVentures` on the frontend (title, category,
    idea, inputs, calc, roadmapDone, viability, date).
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ventures'
    )
    idea = models.ForeignKey(
        BusinessIdea, on_delete=models.SET_NULL, null=True, blank=True, related_name='ventures'
    )
    title = models.CharField(max_length=200)

    # { skills, interests, budget, location, customPrompt, businessName }
    inputs = models.JSONField(default=dict, blank=True)
    # { sellingPrice, unitCost, monthlyFixed, dailyUnits }
    calc = models.JSONField(default=dict, blank=True)
    # { "<stage>-<step>": true, ... }
    roadmap_done = models.JSONField(default=dict, blank=True)
    # cached result of scoring.compute_viability() at last save
    viability = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} ({self.user})'
