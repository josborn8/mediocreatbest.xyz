FROM python:3.12-slim
WORKDIR /app
RUN pip install uv
COPY . .
RUN uv pip install --system -e .
CMD ["hypercorn", "mabxyz.asgi:application", "--bind", "0.0.0.0:8000"]
