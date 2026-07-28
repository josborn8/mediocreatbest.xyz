FROM python:3.12-slim
WORKDIR /app

# Install Node.js for MCP stdio servers (npx)
RUN apt-get update && apt-get install -y --no-install-recommends \
    nodejs npm curl \
    && rm -rf /var/lib/apt/lists/*

RUN pip install uv
COPY . .
RUN uv pip install --system -e .
CMD ["hypercorn", "mabxyz.asgi:application", "--bind", "0.0.0.0:8000"]
