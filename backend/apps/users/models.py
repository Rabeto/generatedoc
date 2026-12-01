from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.organizations.models import Organization


class User(AbstractUser):
    """Custom user tied to an Organization (tenant)."""

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="members",
        null=True,
        blank=True,
    )

    def __str__(self):
        return self.username
