"""Bearer-token authorization for the MCP endpoints.

``django_mcp_wrapper.oauth.bearer_token_authenticate`` accepts *any*
non-expired ``AccessToken`` row — no scope, audience, application or user
check — so a token minted for one repo (or a never-expiring DCR registration
token, or a deactivated user's token) reads every repo. ``require_mcp_token``
replaces that existence check with real authorization: the token must be
unexpired, belong to an active user, and carry the scope of the specific
repository being requested. Because each Application is bound to exactly one
repo scope (see ``mabxyz.scopes``), this also stops cross-repo replay and
rejects the ``oauth2_provider:registration`` scope, which no repo grants.
"""

from __future__ import annotations

from django.http import HttpResponse, HttpRequest

_BEARER_PREFIX = "Bearer "


def _challenge(status: int, *, error: str | None = None,
               description: str | None = None, scope: str | None = None) -> HttpResponse:
    """Build an RFC 6750 WWW-Authenticate challenge response."""
    params = []
    if error:
        params.append(f'error="{error}"')
    if description:
        params.append(f'error_description="{description}"')
    if scope:
        params.append(f'scope="{scope}"')
    header = "Bearer"
    if params:
        header += " " + ", ".join(params)
    body = description or ("Forbidden" if status == 403 else "Unauthorized")
    response = HttpResponse(body, status=status)
    response["WWW-Authenticate"] = header
    return response


def require_mcp_token(request: HttpRequest, required_scope: str) -> HttpResponse | None:
    """Return ``None`` to allow the request, or a 401/403 response to reject it."""
    from oauth2_provider.models import AccessToken

    auth_header = request.META.get("HTTP_AUTHORIZATION", "")
    if not auth_header.startswith(_BEARER_PREFIX):
        return _challenge(401, description="Bearer token required")

    token_string = auth_header[len(_BEARER_PREFIX):]
    try:
        token = AccessToken.objects.select_related("user").get(token=token_string)
    except AccessToken.DoesNotExist:
        return _challenge(401, error="invalid_token", description="Invalid token")

    if token.is_expired():
        return _challenge(401, error="invalid_token", description="Token expired")

    if token.user is None or not token.user.is_active:
        return _challenge(403, description="Token user is inactive")

    if not token.allow_scopes([required_scope]):
        return _challenge(
            403,
            error="insufficient_scope",
            description=f"Token is not authorized for scope {required_scope!r}",
            scope=required_scope,
        )

    return None
