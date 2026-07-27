"""Create an OAuth application for an MCP server.

Usage:

    python manage.py create_mcp_client --name whyhc-mcp

Creates an ``authorization-code`` application pre-registered with Claude's
redirect URI so Claude for Web can complete the OAuth flow.
"""

from __future__ import annotations

import secrets

from django.core.management.base import BaseCommand
from oauth2_provider.models import Application


class Command(BaseCommand):
    help = "Create an OAuth application for an MCP server."

    def add_arguments(self, parser):
        parser.add_argument(
            "--name",
            default="whyhc-mcp",
            help="Human-readable name for the OAuth application.",
        )

    def handle(self, **options):
        # Generate a raw secret ourselves so we can display it before hashing
        raw_secret = secrets.token_urlsafe(32)
        app = Application(
            name=options["name"],
            client_type=Application.CLIENT_CONFIDENTIAL,
            authorization_grant_type=Application.GRANT_AUTHORIZATION_CODE,
            redirect_uris="https://claude.ai/api/mcp/auth_callback",
            client_secret=raw_secret,
        )
        app.save()  # hash_client_secret is True by default — hashes it in pre_save

        self.stdout.write(f"client_id:     {app.client_id}")
        self.stdout.write(f"client_secret: {raw_secret}")
        self.stdout.write(
            f"\nPaste these into Claude's MCP connector configuration.\n"
            f"Claude will use the authorization code flow with PKCE."
        )
