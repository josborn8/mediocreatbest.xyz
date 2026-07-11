"""Views for mabxyz_grd app."""

from __future__ import annotations

from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.generic import ListView

from .models import Post


class PostListView(ListView):
    """Display all published posts."""

    model = Post
    template_name = 'mabxyz_grd/post_list.html'
    context_object_name = 'posts'
    paginate_by = 20

    def get_queryset(self):
        """Only show published posts (published date is not null)."""
        return Post.objects.filter(
            published__isnull=False, hidden__isnull=True
        ).order_by('-published')


def post_detail(request, slug):
    """Display a single post."""
    post = get_object_or_404(
        Post, post_slug=slug, published__isnull=False, hidden__isnull=True
    )
    return render(request, 'mabxyz_grd/post_detail.html', {'post': post})
