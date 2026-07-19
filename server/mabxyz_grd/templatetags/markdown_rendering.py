"""Template tags for rendering Markdown content."""

from __future__ import annotations

from django import template
from django.template.defaultfilters import stringfilter
from django.utils.safestring import mark_safe

import markdown as md

register = template.Library()


@register.filter
@stringfilter
def markdown(value: str) -> str:
    """Render the given string as Markdown to HTML."""
    return mark_safe(md.markdown(value, extensions=['fenced_code', 'codehilite']))
