"""Models for mabxyz_grd app."""

from __future__ import annotations

from django.db import models


class Post(models.Model):
    """A garden post with metadata about its status and development."""

    STATUS_CHOICES = [
        ('seedling', 'Seedling'),
        ('budding', 'Budding'),
        ('evergreen', 'Evergreen'),
    ]
    CONFIDENCE_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]
    EFFORT_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]

    post_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255)
    post_slug = models.SlugField(unique=True)
    body = models.TextField()

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    published = models.DateTimeField(null=True, blank=True)
    hidden = models.DateTimeField(null=True, blank=True)

    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='seedling'
    )
    confidence = models.CharField(
        max_length=20, choices=CONFIDENCE_CHOICES, default='medium'
    )
    effort = models.CharField(max_length=20, choices=EFFORT_CHOICES, default='medium')

    class Meta:
        ordering = ['-updated']

    def __str__(self) -> str:
        return self.name

    @classmethod
    def natural_key(cls) -> tuple[str, ...]:
        return ('post_slug',)
