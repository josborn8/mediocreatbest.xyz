"""Admin for mabxyz_grd app."""

from __future__ import annotations

from django.contrib import admin

from .models import Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('name', 'status', 'confidence', 'effort', 'published', 'updated')
    list_filter = ('status', 'confidence', 'effort', 'published', 'hidden')
    search_fields = ('name', 'body')
    prepopulated_fields = {'post_slug': ('name',)}
    readonly_fields = ('created', 'updated')
