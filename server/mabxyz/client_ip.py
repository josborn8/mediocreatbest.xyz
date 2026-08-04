"""Client IP resolution for django-axes behind the Caddy reverse proxy."""

from __future__ import annotations

import os

from django.http import HttpRequest

_BEHIND_PROXY = os.getenv('MABXYZ_BEHIND_PROXY', '') == 'true'


def client_ip(request: HttpRequest) -> str | None:
    """Return the real client IP to key rate-limiting on.

    Behind Caddy the trustworthy value is the *last* ``X-Forwarded-For`` entry:
    Caddy appends the immediate peer's address, so a client-supplied XFF prefix
    cannot forge it (taking the leftmost entry would be spoofable, and would let
    an attacker scatter guesses across fake IPs to dodge the lockout). When not
    behind a proxy the header is attacker-controlled, so use ``REMOTE_ADDR``.
    """
    if _BEHIND_PROXY:
        forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR', '')
        if forwarded_for:
            return forwarded_for.split(',')[-1].strip()
    return request.META.get('REMOTE_ADDR')
