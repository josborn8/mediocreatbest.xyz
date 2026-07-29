"""MCP wrapper views."""

from __future__ import annotations

import os

from django.conf import settings
from django_mcp_wrapper import StdioMcpWrapper
from django_mcp_wrapper.oauth import bearer_token_authenticate

# Only these env vars are safe to pass to third-party npm code via npx.
_ENV_WHITELIST = frozenset({"PATH", "HOME", "NODE_PATH"})


class _BaseMcpWrapper(StdioMcpWrapper):
    """MCP wrapper that only passes safe env vars to spawned subprocesses.

    Inheriting from this instead of ``StdioMcpWrapper`` ensures that secrets
    such as ``MABXYZ_SECRET_KEY`` and ``MABXYZ_DB_PASS`` are *not* leaked to
    third-party npm code running via ``npx``.
    """

    def get_env(self) -> dict[str, str]:
        env: dict[str, str] = {}
        for key in _ENV_WHITELIST:
            if key in os.environ:
                env[key] = os.environ[key]
        if self.env:
            env.update(self.env)
        return env


class WhyhcMcp(_BaseMcpWrapper):
    """MCP wrapper exposing the whyhc working tree via filesystem server."""

    command = "npx"

    def get_args(self):
        return [
            "-y",
            "@modelcontextprotocol/server-filesystem",
            str(settings.DATA_DIR / "whyhc"),
        ]

    def authenticate(self, request):
        return bearer_token_authenticate(request)


class ClaimsagentWebMcp(_BaseMcpWrapper):
    """MCP wrapper exposing claimsagent-web working tree via filesystem server."""

    command = "npx"

    def get_args(self):
        return [
            "-y",
            "@modelcontextprotocol/server-filesystem",
            str(settings.DATA_DIR / "claimsagent-web"),
        ]

    def authenticate(self, request):
        return bearer_token_authenticate(request)


class CompassMcp(_BaseMcpWrapper):
    """MCP wrapper exposing compass working tree via filesystem server."""

    command = "npx"

    def get_args(self):
        return [
            "-y",
            "@modelcontextprotocol/server-filesystem",
            str(settings.DATA_DIR / "compass"),
        ]

    def authenticate(self, request):
        return bearer_token_authenticate(request)


class PhobosMcp(_BaseMcpWrapper):
    """MCP wrapper exposing phobos working tree via filesystem server."""

    command = "npx"

    def get_args(self):
        return [
            "-y",
            "@modelcontextprotocol/server-filesystem",
            str(settings.DATA_DIR / "phobos"),
        ]

    def authenticate(self, request):
        return bearer_token_authenticate(request)
