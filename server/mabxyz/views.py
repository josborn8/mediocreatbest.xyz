from __future__ import annotations

from django.db import connections
from django.http import JsonResponse
from django.views.decorators.cache import never_cache


@never_cache
def health(request):
    """Health check — verifies database connectivity."""
    try:
        with connections["default"].cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception:
        return JsonResponse(
            {"status": "error", "db": "unreachable"},
            status=503,
        )
    return JsonResponse({"status": "ok", "db": "ok"})
