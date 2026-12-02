from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ("donor", "Blood donor"),
        ("requester", "Blood requester / patient"),
        ("hospital", "Hospital / organization"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"


def get_user_role(user):
    if user.is_staff:
        return "admin"
    try:
        return user.profile.role
    except UserProfile.DoesNotExist:
        return "legacy"
