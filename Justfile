#!/usr/bin/env -S just --justfile

set dotenv-load
set export

[default]
[doc('List available recipes.')]
_default:
    #!/usr/bin/env bash
    set -euo pipefail
    {{ just_executable() }} --justfile '{{ source_file() }}' --list --unsorted

[doc('Check if all system dependencies are available.')]
[group('Environment')]
[no-cd]
Self-Check:
    #!/usr/bin/env bash
    set -euo pipefail
    if ! uv --version > /dev/null 2>&1; then
        echo "Error: uv is not installed" >&2
        exit 1
    fi

alias selfcheck := Self-Check

[doc('Start the Postgres service using docker compose.')]
[group('Environment')]
[no-cd]
Start-Postgres:
    #!/usr/bin/env bash
    set -euo pipefail
    docker compose up --detach postgres

alias startdb := Start-Postgres

[doc('Install project dependencies.')]
[group('Project')]
[no-cd]
Sync-Server:
    #!/usr/bin/env bash
    set -euo pipefail
    uv sync --frozen

alias sync := Sync-Server

[doc('Run a Django management command.')]
[group('Server')]
[no-cd]
[positional-arguments]
Invoke-Manage *args:
    #!/usr/bin/env bash
    set -euo pipefail
    uv run manage.py "$@"

alias manage := Invoke-Manage

[doc('Run a Django management command using docker compose.')]
[group('Server')]
[no-cd]
[positional-arguments]
Invoke-DockerManage *args:
    #!/usr/bin/env bash
    set -euo pipefail
    docker compose exec django \
        python manage.py "$@"

alias dockermanage := Invoke-DockerManage
alias dmanage := Invoke-DockerManage

[doc('Run the development server.')]
[group('Server')]
[no-cd]
Invoke-Server:
    #!/usr/bin/env bash
    set -euo pipefail
    bind="${MABXYZ_SERVER_HTTP_BIND:-127.0.0.1}"
    port="${MABXYZ_SERVER_HTTP_PORT:-8000}"
    uv run hypercorn mabxyz.asgi:application --bind "${bind}:${port}"

alias runserver := Invoke-Server

[doc('Run the test suite.')]
[group('Server')]
[no-cd]
[positional-arguments]
Test-Server *args:
    #!/usr/bin/env bash
    set -euo pipefail
    uv run pytest tests "$@"

alias test := Test-Server

[doc('Lint the server code.')]
[group('Server')]
[no-cd]
[positional-arguments]
Lint-Server *args:
    #!/usr/bin/env bash
    set -euo pipefail
    uv run ruff check --exclude=migrations --exclude=.venv "$@"

alias lint := Lint-Server

[doc('Format the server code.')]
[group('Server')]
[no-cd]
[positional-arguments]
Format-Server *args:
    #!/usr/bin/env bash
    set -euo pipefail
    uv run ruff format --exclude=migrations --exclude=.venv "$@"

alias fmt := Format-Server


[doc('Start the project.')]
[group('Server')]
[no-cd]
[positional-arguments]
Start-Project *args:
    #!/usr/bin/env bash
    set -euo pipefail
    docker compose up --build

alias up := Start-Project
alias start := Start-Project
