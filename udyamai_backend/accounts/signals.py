from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Profile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def ensure_profile(sender, instance, created, **kwargs):
    """Guarantees every User (including superusers made via createsuperuser)
    has a Profile, so UserSerializer never breaks on a missing profile."""
    if created:
        Profile.objects.get_or_create(user=instance)
