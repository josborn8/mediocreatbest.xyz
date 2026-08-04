"""MCP wrapper views."""

from __future__ import annotations

import os

from django.conf import settings
from django_mcp_wrapper import StdioMcpWrapper

from .mcp_auth import require_mcp_token

# Only these env vars are safe to pass to the MCP filesystem server.
_ENV_WHITELIST = frozenset({"PATH", "HOME", "NODE_PATH"})

_SERVER_PATH = (
    "/app/node_modules/@modelcontextprotocol/server-filesystem/dist/index.js"
)


class _BaseMcpWrapper(StdioMcpWrapper):
    """Serve one repository's working tree over MCP, gated by a per-repo scope.

    Subclasses set ``RESOURCE`` to the repo name (a key of
    ``settings.MCP_RESOURCE_SCOPES``); that name selects both the directory the
    filesystem server is pointed at and the OAuth scope a token must carry to
    reach this endpoint. ``get_env`` only forwards safe env vars so secrets such
    as ``MABXYZ_SECRET_KEY`` and ``MABXYZ_DB_PASS`` are never leaked to the
    spawned Node.js process.
    """

    command = "node"
    RESOURCE: str = ""

    def get_env(self) -> dict[str, str]:
        env: dict[str, str] = {}
        for key in _ENV_WHITELIST:
            if key in os.environ:
                env[key] = os.environ[key]
        if self.env:
            env.update(self.env)
        return env

    def get_args(self):
        return [_SERVER_PATH, str(settings.DATA_DIR / self.RESOURCE)]

    def authenticate(self, request):
        return require_mcp_token(request, settings.MCP_RESOURCE_SCOPES[self.RESOURCE])


class WhyhcMcp(_BaseMcpWrapper):
    """MCP wrapper exposing the whyhc working tree via filesystem server."""

    RESOURCE = "whyhc"


class ClaimsagentWebMcp(_BaseMcpWrapper):
    """MCP wrapper exposing claimsagent-web working tree via filesystem server."""

    RESOURCE = "claimsagent-web"


class CompassMcp(_BaseMcpWrapper):
    """MCP wrapper exposing compass working tree via filesystem server."""

    RESOURCE = "compass"


class PhobosMcp(_BaseMcpWrapper):
    """MCP wrapper exposing phobos working tree via filesystem server."""

    RESOURCE = "phobos"
