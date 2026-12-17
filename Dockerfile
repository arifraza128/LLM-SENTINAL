# Multi-stage single-service Dockerfile for Render deployment
# Stage 1: Build React + Vite + Tailwind frontend
FROM node:22-alpine AS frontend-builder

WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Stage 2: Run hardened non-root FastAPI backend serving both /api/* and React SPA
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    SENTINEL_ENVIRONMENT=production \
    SENTINEL_SERVE_FRONTEND=true \
    SENTINEL_DATABASE_URL=sqlite:////data/llm_sentinel.db \
    SENTINEL_ALLOW_EXTERNAL_TARGETS=false \
    SENTINEL_LOG_LEVEL=INFO

WORKDIR /app

RUN groupadd --gid 10001 sentinel \
    && useradd --uid 10001 --gid 10001 --create-home --shell /usr/sbin/nologin sentinel \
    && mkdir -p /data \
    && chown -R sentinel:sentinel /app /data

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --upgrade pip && pip install -r /app/backend/requirements.txt

COPY --chown=sentinel:sentinel backend/app /app/backend/app
COPY --chown=sentinel:sentinel demo_target /app/demo_target
COPY --chown=sentinel:sentinel --from=frontend-builder /build/frontend/dist /app/frontend/dist

WORKDIR /app/backend
USER 10001:10001

EXPOSE 10000

# Render injects $PORT dynamically (defaults to 10000 on Render)
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
