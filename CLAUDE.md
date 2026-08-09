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
docker compose exec django python manage.py enroll_admin_otp --user <you>
```

The Django server listens on `:8000`; Caddy reverse-proxies
`mediocreatbest.xyz` → `:8000`.

### Admin login hardening

The `/admin/login/` view fronts both the Django admin and the OAuth
authorization flow, so it is protected two ways:

- **Brute-force lockout** (`django-axes`): a client is locked out after 5
  failed logins, keyed on the real client IP (the last `X-Forwarded-For` hop
  behind Caddy — see `server/mabxyz/client_ip.py`) and username, with a 1-hour
  cool-off. Clear a lockout with `manage.py axes_reset`.
- **MFA** (`django-otp`): the admin is served by `OTPAdminSite`, so a verified
  TOTP device is required to load any admin page. **Enroll a device before
  relying on MFA** — until you do, the admin is inaccessible:

  ```sh
  docker compose exec django python manage.py enroll_admin_otp --user <you>
  ```

  Scan the printed `otpauth://` URL into an authenticator app and keep the
  one-time backup tokens somewhere safe.

## MCP endpoints

Each endpoint is a filesystem MCP server pointed at the corresponding git working
tree under `/app/data/` (mounted from `./data/` on the host). Auth is OAuth 2.0
bearer tokens only (`django-oauth-toolkit`).

| Endpoint               | Repo                                                                          |
| ---------------------- | ----------------------------------------------------------------------------- |
| `/mcp/whyhc`           | [visualiz-ai/whyhc](https://github.com/visualiz-ai/whyhc)                     |
| `/mcp/claimsagent-web` | [visualiz-ai/claimsagent-web](https://github.com/visualiz-ai/claimsagent-web) |
| `/mcp/compass`         | [seelabutk/compass](https://github.com/seelabutk/compass)                     |
| `/mcp/phobos`          | [seelabutk/phobos](https://github.com/seelabutk/phobos)                       |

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
