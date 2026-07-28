from __future__ import annotations

from django.db import connections
from django.http import JsonResponse


def health(request):
    """Health check — verifies database connectivity."""
    try:
        connections["default"].cursor()
    except Exception:
        return JsonResponse(
            {"status": "error", "db": "unreachable"},
            status=503,
        )
    return JsonResponse({"status": "ok", "db": "ok"})
