# Multi-stage Dockerfile for Coolify deployment
ARG PYTHON_VERSION=3.12

# Stage 1: Builder - install UV and dependencies
FROM --platform=linux/amd64 python:${PYTHON_VERSION}-bookworm AS builder

WORKDIR /app

# Install UV
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies in /app/.venv
RUN uv sync --frozen --no-dev

# Stage 2: Runtime - slim image
FROM --platform=linux/amd64 python:${PYTHON_VERSION}-slim

# Non-root user
RUN groupadd -r appuser && useradd -r -g appuser -u 1000 appuser

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /app/.venv /app/.venv

# Copy source code
COPY src/ /app/src/

# Environment variables
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH="/app"
ENV PYTHONUNBUFFERED=1

USER appuser

EXPOSE 8080

# Health check for Coolify
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')"

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8080"]
