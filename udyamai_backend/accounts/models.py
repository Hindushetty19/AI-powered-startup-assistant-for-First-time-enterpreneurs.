from django.conf import settings
from django.db import models


class Profile(models.Model):
    """
    Extra fields on top of Django's built-in User, matching the
    `state.user = { name, email, role, avatar, savedVentures }` object
    used on the frontend.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile'
    )
    role = models.CharField(max_length=100, default='Entrepreneur')
    avatar = models.CharField(max_length=10, default='👨‍🌾')
    is_hindi = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} profile'
