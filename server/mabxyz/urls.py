"""URL configuration for mabxyz project."""

from __future__ import annotations

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from oauth2_provider.urls import metadata_urlpatterns

from .mcp_wrappers import WhyhcMcp, ClaimsagentWebMcp, CompassMcp, PhobosMcp
from .views import health

urlpatterns = [
    path('health/', health, name='health'),
    path('admin/', admin.site.urls, name='admin'),
    path('mcp/whyhc', WhyhcMcp.as_view()),
    path('mcp/claimsagent-web', ClaimsagentWebMcp.as_view()),
    path('mcp/compass', CompassMcp.as_view()),
    path('mcp/phobos', PhobosMcp.as_view()),
    path('', include('mabxyz_grd.urls')),
    path('o/', include('oauth2_provider.urls', namespace='oauth2_provider')),
    *metadata_urlpatterns,
    *static(settings.STATIC_URL, document_root=settings.STATIC_ROOT),
    *static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT),
]
