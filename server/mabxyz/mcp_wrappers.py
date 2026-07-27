"""MCP wrapper views."""

from __future__ import annotations

from django.conf import settings
from django_mcp_wrapper import StdioMcpWrapper
from django_mcp_wrapper.oauth import bearer_token_authenticate


class WhyhcMcp(StdioMcpWrapper):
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


class ClaimsagentWebMcp(StdioMcpWrapper):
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


class CompassMcp(StdioMcpWrapper):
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


class PhobosMcp(StdioMcpWrapper):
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
