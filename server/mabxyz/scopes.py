"""OAuth scopes backend that binds each MCP client to one repository.

``create_mcp_client`` names every Application after the repository it serves.
This backend uses that name to grant the Application exactly its repo's scope —
as both the *available* and the *default* scope — so a token can only ever be
issued with the scope of the single repo it was created for, whatever the
client requests. Applications whose name is not a known repo get no scopes.
"""

from __future__ import annotations

from django.conf import settings
from oauth2_provider.scopes import SettingsScopes


class PerApplicationMcpScopes(SettingsScopes):
    def _scopes_for(self, application) -> list[str]:
        if application is None:
            return []
        scope = settings.MCP_RESOURCE_SCOPES.get(application.name)
        return [scope] if scope else []

    def get_available_scopes(self, application=None, request=None, *args, **kwargs):
        return self._scopes_for(application)

    def get_default_scopes(self, application=None, request=None, *args, **kwargs):
        return self._scopes_for(application)
