"""Django settings for mabxyz project."""

from __future__ import annotations

import os
from pathlib import Path

_REQUIRED_ENV_VARS = [
    'MABXYZ_SECRET_KEY',
    'MABXYZ_DB_NAME',
    'MABXYZ_DB_USER',
    'MABXYZ_DB_PASS',
    'MABXYZ_DB_PORT',
]
_missing = [var for var in _REQUIRED_ENV_VARS if var not in os.environ]
if _missing:
    msg = f'Missing required environment variables: {", ".join(_missing)}'
    raise RuntimeError(msg)


BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / 'data'

DEBUG = os.getenv('MABXYZ_DEV_MODE', '') == 'true'
SECRET_KEY = os.environ['MABXYZ_SECRET_KEY']

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv('MABXYZ_ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')
    if host.strip()
]
CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.getenv('MABXYZ_CSRF_TRUSTED_ORIGINS', '').split(',')
    if origin.strip()
]

# Behind a TLS-terminating proxy (Caddy), the request reaches Django over
# plain HTTP. Without this, request.is_secure() is False, so Django compares
# the browser's https:// Origin against an http:// target and rejects POSTs
# (admin login, OAuth2 flows). Caddy must be configured to set the
# X-Forwarded-Proto header (see Caddyfile).
if os.getenv('MABXYZ_BEHIND_PROXY', '') == 'true':
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Force secure cookies in production (behind Caddy TLS termination).
# In dev mode (DEBUG=True), allow plain HTTP so local development works.
if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 86400  # 1 day

AUTH_USER_MODEL = 'mabxyz_usr.User'

INSTALLED_APPS = [
    # Django apps
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Third-party apps
    'oauth2_provider',
    # Local apps
    'mabxyz',
    'mabxyz_usr',
    'mabxyz_grd',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'mabxyz.urls'

LOGIN_URL = '/admin/login/'

# Per-repository OAuth scopes. Each MCP endpoint requires its own scope, and an
# Application is bound to exactly one repo's scope by name (see
# mabxyz.scopes.PerApplicationMcpScopes and create_mcp_client), so a token
# issued for one repo cannot read another.
MCP_RESOURCE_SCOPES = {
    'whyhc': 'mcp:whyhc',
    'claimsagent-web': 'mcp:claimsagent-web',
    'compass': 'mcp:compass',
    'phobos': 'mcp:phobos',
}

# OAuth 2.0 — tell oauth2_provider where the authorization server lives
OAUTH2_PROVIDER = {
    "OIDC_ISS_ENDPOINT": "https://mediocreatbest.xyz/o",
    "OAUTH2_PROTECTED_RESOURCE_AUTHORIZATION_SERVERS": [
        "https://mediocreatbest.xyz/o",
    ],
    # Require PKCE for all authorization code flows (prevents interception
    # attacks where an attacker who steals the authorization code could
    # exchange it for a token without a code verifier).
    "PKCE_REQUIRED": True,
    # Enable Dynamic Client Registration so Claude can register itself
    "DCR_ENABLED": True,
    # Allow unauthenticated DCR (Claude's MCP client registers before auth)
    "DCR_REGISTRATION_PERMISSION_CLASSES": (
        "mabxyz.dcr_permissions.RestrictedDCRPermission",
    ),
    # Token security: short-lived access tokens, 24hr refresh with rotation
    "ACCESS_TOKEN_EXPIRE_SECONDS": 3600,       # 1 hour
    "REFRESH_TOKEN_EXPIRE_SECONDS": 86400,     # 24 hours
    "ROTATE_REFRESH_TOKEN": True,              # rotate on each refresh
    # Only the per-repo MCP scopes exist, and each Application may be granted
    # only its own (PerApplicationMcpScopes). No blanket default scope: a token
    # gets exactly its client's repo scope even if the client requests none.
    "SCOPES": {scope: f"Read the {repo} repository over MCP"
               for repo, scope in MCP_RESOURCE_SCOPES.items()},
    "DEFAULT_SCOPES": [],
    "SCOPES_BACKEND_CLASS": "mabxyz.scopes.PerApplicationMcpScopes",
}

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'mabxyz.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ['MABXYZ_DB_NAME'],
        'USER': os.environ['MABXYZ_DB_USER'],
        'PASSWORD': os.environ['MABXYZ_DB_PASS'],
        'HOST': os.environ.get('MABXYZ_DB_HOST', 'localhost'),
        'PORT': os.environ['MABXYZ_DB_PORT'],
    }
}

# psycopg connection pool, shared by every request thread in the process.
# Under ASGI (hypercorn) each request's sync view runs in a fresh thread
# that is destroyed at request end, so without a pool every request opens
# a fresh DB connection that is never reused. Budget max_size against the
# DB's connection cap.
_DB_POOL_MAX_SIZE = int(os.getenv('MABXYZ_DB_POOL_MAX_SIZE', '0'))
if _DB_POOL_MAX_SIZE:
    DATABASES['default']['OPTIONS'] = {
        'pool': {
            'min_size': int(os.getenv('MABXYZ_DB_POOL_MIN_SIZE', '2')),
            'max_size': _DB_POOL_MAX_SIZE,
        },
    }

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = DATA_DIR / 'static'

MEDIA_URL = '/media/'
MEDIA_ROOT = DATA_DIR / 'media'
