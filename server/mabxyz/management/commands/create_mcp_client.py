"""Create an OAuth application for an MCP server.

Usage:

    python manage.py create_mcp_client --repo whyhc

Creates an ``authorization-code`` application pre-registered with Claude's
redirect URI so Claude for Web can complete the OAuth flow. The Application is
named after the repository, which binds it to that repo's scope
(``mabxyz.scopes.PerApplicationMcpScopes``): a token issued for this client can
only ever carry ``mcp:<repo>`` and therefore can only read that one repo.
"""

from __future__ import annotations

import secrets

from django.conf import settings
from django.core.management.base import BaseCommand
from oauth2_provider.models import Application


class Command(BaseCommand):
    help = "Create an OAuth application for one MCP repository."

    def add_arguments(self, parser):
        parser.add_argument(
            "--repo",
            required=True,
            choices=sorted(settings.MCP_RESOURCE_SCOPES),
            help="Which repository this client may access.",
        )

    def handle(self, **options):
        repo = options["repo"]
        scope = settings.MCP_RESOURCE_SCOPES[repo]

        # Generate a raw secret ourselves so we can display it before hashing.
        raw_secret = secrets.token_urlsafe(32)
        # name == repo is load-bearing: the scopes backend binds an Application
        # to its repo scope by this name.
        app = Application(
            name=repo,
            client_type=Application.CLIENT_CONFIDENTIAL,
            authorization_grant_type=Application.GRANT_AUTHORIZATION_CODE,
            redirect_uris="https://claude.ai/api/mcp/auth_callback",
            client_secret=raw_secret,
        )
        app.save()  # hash_client_secret is True by default — hashes it in pre_save

        self.stdout.write(f"client_id:     {app.client_id}")
        self.stdout.write(f"client_secret: {raw_secret}")
        self.stdout.write(f"scope:         {scope}")
        self.stdout.write(
            f"\nPaste the client_id/client_secret into Claude's MCP connector "
            f"for {repo}.\nClaude will use the authorization code flow with PKCE; "
            f"the token is scoped to {scope} only."
        )
