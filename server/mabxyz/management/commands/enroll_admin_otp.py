"""Enroll a TOTP device (and backup tokens) for an admin user.

Because the admin is served by ``OTPAdminSite``, a verified OTP device is
required to load any admin page. Run this once per operator before relying on
MFA, otherwise the admin is inaccessible::

    python manage.py enroll_admin_otp --user admin

Scan the printed ``otpauth://`` URL into an authenticator app (or key in the
base32 secret). Keep the one-time backup tokens somewhere safe — they let you
in if you lose the authenticator.
"""

from __future__ import annotations

import base64

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django_otp.plugins.otp_static.models import StaticDevice, StaticToken
from django_otp.plugins.otp_totp.models import TOTPDevice

BACKUP_TOKEN_COUNT = 10


class Command(BaseCommand):
    help = "Enroll a TOTP device and backup tokens for an admin user."

    def add_arguments(self, parser):
        parser.add_argument(
            "--user",
            help="Username to enroll. Defaults to the sole superuser if there "
            "is exactly one.",
        )
        parser.add_argument(
            "--force",
            action="store_true",
            help="Replace any existing TOTP/backup devices for the user.",
        )

    def _resolve_user(self, username):
        User = get_user_model()
        if username:
            try:
                return User.objects.get(**{User.USERNAME_FIELD: username})
            except User.DoesNotExist as exc:
                raise CommandError(f"No user {username!r}.") from exc
        supers = list(User.objects.filter(is_superuser=True))
        if len(supers) == 1:
            return supers[0]
        raise CommandError(
            "Pass --user: there is not exactly one superuser to default to."
        )

    def handle(self, **options):
        user = self._resolve_user(options["user"])

        existing = TOTPDevice.objects.filter(user=user)
        if existing.exists() and not options["force"]:
            raise CommandError(
                f"{user} already has a TOTP device; pass --force to replace it."
            )
        if options["force"]:
            existing.delete()
            StaticDevice.objects.filter(user=user, name="backup").delete()

        totp = TOTPDevice.objects.create(user=user, name="default", confirmed=True)

        backup = StaticDevice.objects.create(user=user, name="backup", confirmed=True)
        tokens = []
        for _ in range(BACKUP_TOKEN_COUNT):
            token = StaticToken.random_token()
            StaticToken.objects.create(device=backup, token=token)
            tokens.append(token)

        self.stdout.write(self.style.SUCCESS(f"Enrolled TOTP for {user}."))
        self.stdout.write("")
        self.stdout.write("Scan this into an authenticator app:")
        self.stdout.write(f"  {totp.config_url}")
        self.stdout.write("")
        secret = base64.b32encode(totp.bin_key).decode("ascii")
        self.stdout.write(f"Or key in the secret manually: {secret}")
        self.stdout.write("")
        self.stdout.write("One-time backup tokens (store securely):")
        for token in tokens:
            self.stdout.write(f"  {token}")
