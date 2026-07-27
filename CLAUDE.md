# mabxyz

Django project serving [mediocreatbest.xyz](https://mediocreatbest.xyz).
Exposes the [whyhc](https://github.com/visualiz-ai/whyhc) codebase through an MCP
filesystem server wrapped behind Streamable HTTP with OAuth 2.0.

## Prerequisites

- Docker Compose (services: postgres, django, caddy)
- Node.js is baked into the Docker image (needed for `npx` MCP server)
- `.env` must define: `MABXYZ_SECRET_KEY`, `MABXYZ_DB_NAME`, `MABXYZ_DB_USER`,
  `MABXYZ_DB_PASS`, `MABXYZ_DB_PORT`

## Quickstart

```sh
docker compose up --build -d          # start all services
docker compose exec django python manage.py migrate
```

The Django server listens on `:8000`; Caddy reverse-proxies
`mediocreatbest.xyz` → `:8000`.

## MCP endpoint

`/mcp/whyhc` — filesystem MCP server pointed at `/app/data/whyhc`
(the whyhc git working tree, mounted from `./data/whyhc` on the host).

Auth is OAuth 2.0 bearer tokens only (`django-oauth-toolkit`).

## OAuth 2.0 flow

- **Authorization server**: `https://mediocreatbest.xyz/o`
- **Protected resource**: `https://mediocreatbest.xyz/mcp/whyhc`

| Endpoint | Purpose |
|---|---|
| `/.well-known/oauth-authorization-server` | RFC 8414 metadata (issuer, endpoints) |
| `/.well-known/oauth-protected-resource/mcp/whyhc` | RFC 9728 resource metadata |
| `/o/register/` | RFC 7591 dynamic client registration |
| `/o/authorize/` | Authorization code + PKCE |
| `/o/token/` | Token endpoint |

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
5. Client calls `/mcp/whyhc` with `Authorization: Bearer <token>`.

## whyhc checkout

The whyhc repo lives at `./data/whyhc` on the host (not committed — it's
in `.gitignore`). The `.git` directory is stored *separately* at
`./data/whyhc.git` (via `git clone --separate-git-dir`) so the filesystem
MCP server cannot see git history, config, or objects.

```sh
# Initial clone
git clone --separate-git-dir=./data/whyhc.git \
    git@github.com:visualiz-ai/whyhc.git ./data/whyhc

# Delete the .git pointer file so MCP sees zero git metadata
rm ./data/whyhc/.git

# Pull updates
./data/whyhc.sh   # sets GIT_DIR + GIT_WORK_TREE and runs git pull
```

## Key files

| Path | Purpose |
|---|---|
| `server/mabxyz/mcp_wrappers.py` | `WhyhcMcp` — `StdioMcpWrapper` subclass |
| `server/mabxyz/management/commands/create_mcp_client.py` | Management command for OAuth client creation |
| `server/mabxyz/settings.py` | `OAUTH2_PROVIDER` dict, `LOGIN_URL` |
| `server/mabxyz/urls.py` | MCP route + oauth2_provider URLs + well-known metadata |
| `Dockerfile` | Node.js installed for npx, Django on hypercorn |
| `compose.yaml` | postgres + django + caddy, `./data:/app/data` volume |
| `Caddyfile` | `mediocreatbest.xyz` → `:8000` |
