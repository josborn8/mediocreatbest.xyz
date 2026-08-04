"""Tests for the restricted Dynamic Client Registration permission.

The permission must validate ``redirect_uris`` against the *same* JSON body the
registration view parses, so a body that is simultaneously valid urlencoded and
valid JSON cannot smuggle an un-allowlisted redirect URI past the check.
"""

from __future__ import annotations

import json

from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.http import QueryDict
from django.test import RequestFactory, TestCase

from mabxyz.dcr_permissions import ALLOWED_REDIRECT_URIS, RestrictedDCRPermission

User = get_user_model()

ALLOWED = "https://claude.ai/api/mcp/auth_callback"
EVIL = "https://evil.example/cb"


def _request(factory: RequestFactory, body: str, *, user):
    request = factory.post(
        "/o/register/", data=body, content_type="application/x-www-form-urlencoded"
    )
    request.user = user
    # The permission enforces CSRF via IsAuthenticatedDCRPermission; bypass the
    # token check here so the test exercises the allowlist logic directly.
    request._dont_enforce_csrf_checks = True
    return request


class RestrictedDCRPermissionTest(TestCase):
    def setUp(self) -> None:
        self.factory = RequestFactory()
        self.user = User.objects.create_user(username="op", password="x")
        self.perm = RestrictedDCRPermission()

    def test_allowlisted_json_redirect_is_permitted(self) -> None:
        body = json.dumps({"redirect_uris": [ALLOWED]})
        self.assertTrue(self.perm.has_permission(_request(self.factory, body, user=self.user)))

    def test_parser_differential_body_is_rejected(self) -> None:
        # Valid JSON whose redirect_uris is the attacker URI, but whose
        # form-decoded redirect_uris is the allowlisted one. The OLD code read
        # request.POST and would have been fooled; the fix reads the JSON body.
        body = (
            '{"redirect_uris": ["' + EVIL + '"], '
            '"x": "&redirect_uris=' + ALLOWED + '&y="}'
        )
        # Sanity: the form-decoded view really does say "allowed" (the trap).
        self.assertEqual(QueryDict(body).get("redirect_uris"), ALLOWED)
        # But the JSON body says "evil", so the permission must reject it.
        self.assertFalse(self.perm.has_permission(_request(self.factory, body, user=self.user)))

    def test_non_allowlisted_redirect_is_rejected(self) -> None:
        body = json.dumps({"redirect_uris": [EVIL]})
        self.assertFalse(self.perm.has_permission(_request(self.factory, body, user=self.user)))

    def test_mixed_allowed_and_evil_is_rejected(self) -> None:
        body = json.dumps({"redirect_uris": [ALLOWED, EVIL]})
        self.assertFalse(self.perm.has_permission(_request(self.factory, body, user=self.user)))

    def test_anonymous_user_is_rejected(self) -> None:
        body = json.dumps({"redirect_uris": [ALLOWED]})
        self.assertFalse(self.perm.has_permission(_request(self.factory, body, user=AnonymousUser())))

    def test_non_json_body_is_rejected(self) -> None:
        body = "redirect_uris=" + ALLOWED
        self.assertFalse(self.perm.has_permission(_request(self.factory, body, user=self.user)))

    def test_empty_redirect_uris_is_rejected(self) -> None:
        body = json.dumps({"redirect_uris": []})
        self.assertFalse(self.perm.has_permission(_request(self.factory, body, user=self.user)))

    def test_allowlist_contains_only_claude_callback(self) -> None:
        self.assertEqual(ALLOWED_REDIRECT_URIS, frozenset({ALLOWED}))
