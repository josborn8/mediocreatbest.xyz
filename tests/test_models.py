"""Tests for mabxyz models."""

from __future__ import annotations

from django.contrib.auth import get_user_model
from django.test import TestCase

from mabxyz_grd.models import Post

User = get_user_model()


class PostModelTest(TestCase):
    """Test the Post model."""

    def setUp(self) -> None:
        """Create test data."""
        self.post = Post.objects.create(
            name='Test Post',
            post_slug='test-post',
            body='This is a test post.',
            status='seedling',
            confidence='low',
            effort='high',
        )

    def test_post_creation(self) -> None:
        """Test that a post can be created."""
        self.assertEqual(self.post.name, 'Test Post')
        self.assertEqual(self.post.post_slug, 'test-post')
        self.assertEqual(self.post.status, 'seedling')

    def test_post_str(self) -> None:
        """Test post string representation."""
        self.assertEqual(str(self.post), 'Test Post')

    def test_post_natural_key(self) -> None:
        """Test post natural key."""
        self.assertEqual(Post.natural_key(), ('post_slug',))
