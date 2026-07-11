"""Models for mabxyz_usr app."""

from __future__ import annotations

from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Custom user model for future extension."""

    class Meta:
        app_label = 'mabxyz_usr'
