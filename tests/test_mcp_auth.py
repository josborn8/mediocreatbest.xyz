"""Tests for MCP bearer-token authorization and per-application scope binding."""

from __future__ import annotations

from datetime import datetime, timedelta
from datetime import timezone as dt_timezone

from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from django.utils import timezone
from oauth2_provider.models import AccessToken, Application

from mabxyz.mcp_auth import require_mcp_token
from mabxyz.scopes import PerApplicationMcpScopes

User = get_user_model()
WHYHC = "mcp:whyhc"


class RequireMcpTokenTest(TestCase):
    def setUp(self) -> None:
        self.factory = RequestFactory()
        self.user = User.objects.create_user(username="op", is_active=True)
        self.inactive = User.objects.create_user(username="ghost", is_active=False)
        self.whyhc = Application.objects.create(
            name="whyhc",
            client_type=Application.CLIENT_CONFIDENTIAL,
            authorization_grant_type=Application.GRANT_AUTHORIZATION_CODE,
            redirect_uris="https://claude.ai/api/mcp/auth_callback",
        )

    def _token(self, value, *, scope=WHYHC, user=None, expires=None):
        return AccessToken.objects.create(
            token=value,
            application=self.whyhc,
            user=user or self.user,
            scope=scope,
            expires=expires or (timezone.now() + timedelta(hours=1)),
        )

    def _call(self, header=None):
        extra = {"HTTP_AUTHORIZATION": header} if header is not None else {}
        request = self.factory.post("/mcp/whyhc", **extra)
        return require_mcp_token(request, WHYHC)

    def _status(self, header):
        result = self._call(header)
        return result.status_code if result is not None else None

    def test_valid_token_with_scope_is_allowed(self):
        self._token("ok")
        self.assertIsNone(self._call("Bearer ok"))

    def test_missing_header_is_401(self):
        self.assertEqual(self._status(None), 401)

    def test_non_bearer_header_is_401(self):
        self.assertEqual(self._status("Basic abc"), 401)

    def test_unknown_token_is_401(self):
        self.assertEqual(self._status("Bearer nope"), 401)

    def test_expired_token_is_401(self):
        self._token("old", expires=timezone.now() - timedelta(hours=1))
        self.assertEqual(self._status("Bearer old"), 401)

    def test_inactive_user_is_403(self):
        self._token("ghosttok", user=self.inactive)
        self.assertEqual(self._status("Bearer ghosttok"), 403)

    def test_wrong_repo_scope_is_403(self):
        # A token scoped to another repo must not reach /mcp/whyhc.
        self._token("compasstok", scope="mcp:compass")
        self.assertEqual(self._status("Bearer compasstok"), 403)

    def test_registration_scope_is_403(self):
        # A never-expiring DCR registration token must not read a repo.
        self._token(
            "regtok",
            scope="oauth2_provider:registration",
            expires=datetime(9999, 12, 31, tzinfo=dt_timezone.utc),
        )
        self.assertEqual(self._status("Bearer regtok"), 403)

    def test_scopeless_token_is_403(self):
        self._token("empty", scope="")
        self.assertEqual(self._status("Bearer empty"), 403)

    def test_403_reports_insufficient_scope(self):
        self._token("compasstok", scope="mcp:compass")
        result = self._call("Bearer compasstok")
        self.assertIn("insufficient_scope", result["WWW-Authenticate"])
        self.assertIn(WHYHC, result["WWW-Authenticate"])


class PerApplicationMcpScopesTest(TestCase):
    def setUp(self) -> None:
        self.backend = PerApplicationMcpScopes()
        self.whyhc = Application.objects.create(
            name="whyhc",
            client_type=Application.CLIENT_CONFIDENTIAL,
            authorization_grant_type=Application.GRANT_AUTHORIZATION_CODE,
            redirect_uris="https://claude.ai/api/mcp/auth_callback",
        )
        self.stranger = Application.objects.create(
            name="not-a-repo",
            client_type=Application.CLIENT_CONFIDENTIAL,
            authorization_grant_type=Application.GRANT_AUTHORIZATION_CODE,
            redirect_uris="https://claude.ai/api/mcp/auth_callback",
        )

    def test_app_gets_only_its_repo_scope(self):
        self.assertEqual(self.backend.get_available_scopes(self.whyhc), [WHYHC])
        self.assertEqual(self.backend.get_default_scopes(self.whyhc), [WHYHC])

    def test_unknown_app_gets_no_scopes(self):
        self.assertEqual(self.backend.get_available_scopes(self.stranger), [])
        self.assertEqual(self.backend.get_default_scopes(self.stranger), [])

    def test_no_application_gets_no_scopes(self):
        self.assertEqual(self.backend.get_default_scopes(None), [])

    def test_all_repo_scopes_are_declared(self):
        self.assertEqual(set(self.backend.get_all_scopes()), {
            "mcp:whyhc", "mcp:claimsagent-web", "mcp:compass", "mcp:phobos",
        })
