"""Custom DCR permission classes for mabxyz."""

from __future__ import annotations

from oauth2_provider.dcr import AllowAllDCRPermission

ALLOWED_REDIRECT_URIS: frozenset[str] = frozenset({
    "https://claude.ai/api/mcp/auth_callback",
})


class RestrictedDCRPermission(AllowAllDCRPermission):
    """Only allow authenticated users to register OAuth clients,
    and restrict ``redirect_uris`` to a known allowlist."""

    def has_permission(self, request, *args, **kwargs):
        if not request.user or not request.user.is_authenticated:
            return False
        redirect_uris = request.POST.get("redirect_uris", "").strip()
        return redirect_uris in ALLOWED_REDIRECT_URIS
