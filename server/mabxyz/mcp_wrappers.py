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
