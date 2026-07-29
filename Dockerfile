FROM python:3.12-slim
WORKDIR /app

# Install Node.js for MCP stdio servers (npx)
RUN apt-get update && apt-get install -y --no-install-recommends \
    nodejs npm curl \
    && rm -rf /var/lib/apt/lists/*

RUN pip install uv
COPY . .
RUN uv pip install --system -e .

# Pre-install MCP filesystem server — pinned version with lockfile integrity
COPY package.json package-lock.json ./
RUN npm ci --production && npm cache clean --force

# Drop root privileges. This is a defense-in-depth measure:
# if an attacker achieves code execution (npm supply chain, MCP
# exploit, etc.), they are limited to the appuser account rather
# than root inside the container.
#
# NOTE: The /app/data volume is a host mount. Its files are
# world-readable by default (git 644/755), so appuser can read
# them. If write access is ever needed, match the container UID
# to the host UID with  --build-arg UID=$(id -u)  in the
# Dockerfile or use  user:  in compose.yaml.
RUN useradd -r -d /home/appuser -m -s /bin/false appuser
USER appuser
CMD ["hypercorn", "mabxyz.asgi:application", "--bind", "0.0.0.0:8000"]
