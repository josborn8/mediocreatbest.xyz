"""Custom DCR permission classes for mabxyz."""

from __future__ import annotations

import json

from oauth2_provider.dcr import IsAuthenticatedDCRPermission

ALLOWED_REDIRECT_URIS: frozenset[str] = frozenset({
    "https://claude.ai/api/mcp/auth_callback",
})


class RestrictedDCRPermission(IsAuthenticatedDCRPermission):
    """Allow dynamic client registration only to authenticated users whose
    every requested ``redirect_uri`` is on a known allowlist.

    Two things matter for this to actually constrain what gets registered:

    1. **Same parse as the view.** The registration view reads
       ``redirect_uris`` from ``json.loads(request.body)``
       (``oauth2_provider.views.dynamic_client_registration``). Validating a
       *different* representation — ``request.POST``, i.e. the form-decoded
       body — lets a single request body that is simultaneously valid
       urlencoded *and* valid JSON present an allowlisted URI to the guard
       while registering an attacker-controlled one. We therefore validate the
       JSON body, exactly what the view uses.

    2. **CSRF is still enforced.** The DCR view is ``csrf_exempt``, so a
       permission class that authenticates via the session cookie must run
       Django's CSRF check itself. Subclassing ``IsAuthenticatedDCRPermission``
       (rather than ``AllowAllDCRPermission``) keeps that protection: it calls
       ``oauth2_provider.dcr.enforce_csrf`` for session-authenticated requests.
    """

    def has_permission(self, request) -> bool:
        # Read (and cache) the raw body before the CSRF check touches
        # request.POST, so we parse the same bytes the view will.
        try:
            data = json.loads(request.body)
        except (ValueError, TypeError):
            return False
        if not isinstance(data, dict):
            return False

        # Authentication + CSRF (IsAuthenticatedDCRPermission handles both).
        if not super().has_permission(request):
            return False

        redirect_uris = data.get("redirect_uris")
        if not isinstance(redirect_uris, list) or not redirect_uris:
            return False
        return all(
            isinstance(uri, str) and uri in ALLOWED_REDIRECT_URIS
            for uri in redirect_uris
        )
