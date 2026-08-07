# mabxyz

Django project serving [mediocreatbest.xyz](https://mediocreatbest.xyz).
OAuth 2.0 infrastructure is in place for future MCP endpoint support.

## Prerequisites

- Docker Compose (services: postgres, django, caddy)
- `.env` must define: `MABXYZ_SECRET_KEY`, `MABXYZ_DB_NAME`, `MABXYZ_DB_USER`,
  `MABXYZ_DB_PASS`, `MABXYZ_DB_PORT`

## Quickstart

```sh
docker compose up --build -d          # start all services
docker compose exec django python manage.py migrate
```

The Django server listens on `:8000`; Caddy reverse-proxies
`mediocreatbest.xyz` → `:8000`.

## OAuth 2.0 flow

- **Authorization server**: `https://mediocreatbest.xyz/o`

| Endpoint                                  | Purpose                               |
| ----------------------------------------- | ------------------------------------- |
| `/.well-known/oauth-authorization-server` | RFC 8414 metadata (issuer, endpoints) |
| `/.well-known/oauth-protected-resource/*` | RFC 9728 resource metadata (per path) |
| `/o/register/`                            | RFC 7591 dynamic client registration  |
| `/o/authorize/`                           | Authorization code + PKCE             |
| `/o/token/`                               | Token endpoint                        |

### Creating an OAuth client for an MCP connector

```sh
docker compose exec django python manage.py create_mcp_client --name whyhc-mcp
```

This creates an `authorization-code` grant Application with
`redirect_uri=https://claude.ai/api/mcp/auth_callback`. Paste the output
`client_id` and `client_secret` into the MCP connector configuration (e.g.
Claude for Web).

### How the OAuth flow works

1. MCP client discovers the authorization server at
   `/.well-known/oauth-authorization-server`.
2. If DCR is enabled (`DCR_ENABLED: True` in `OAUTH2_PROVIDER` settings),
   the client can register at `/o/register/`. Claude for Web does not use
   DCR — use the management command instead.
3. User is redirected to `/o/authorize/` → login via `/admin/login/` →
   consent screen → redirect back to the client's `redirect_uri` with a
   `code`.
4. Client exchanges the code at `/o/token/` for an access token.
5. Client calls the protected resource with `Authorization: Bearer <token>`.

## Key files

| Path                               | Purpose                                              |
| ---------------------------------- | ---------------------------------------------------- |
| `server/mabxyz/settings.py`        | `OAUTH2_PROVIDER` dict, `LOGIN_URL`                  |
| `server/mabxyz/urls.py`            | oauth2_provider URLs + well-known metadata           |
| `server/mabxyz/dcr_permissions.py` | Restricted DCR permission class                      |
| `Dockerfile`                       | Django on hypercorn                                  |
| `compose.yaml`                     | postgres + django + caddy, `./data:/app/data` volume |
| `Caddyfile`                        | `mediocreatbest.xyz` → `:8000`                       |
