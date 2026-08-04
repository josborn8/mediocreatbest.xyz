"""App configuration for the mabxyz project app."""

from __future__ import annotations

from django.apps import AppConfig


class MabxyzConfig(AppConfig):
    name = 'mabxyz'

    def ready(self) -> None:
        # Require a verified OTP device to reach the Django admin. Because the
        # OAuth authorization flow logs in through the same /admin/login/ view
        # (LOGIN_URL), this puts MFA in front of the whole MCP surface.
        # django-otp ships OTPAdminSite for exactly this; swapping the default
        # site's class preserves every existing admin registration.
        from django.contrib import admin
        from django_otp.admin import OTPAdminSite

        if not isinstance(admin.site, OTPAdminSite):
            admin.site.__class__ = OTPAdminSite
