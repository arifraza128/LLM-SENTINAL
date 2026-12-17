# Hardened, non-root Dockerfile for LLM Sentinel FastAPI Backend
# Build context: repository root (so both backend/ and demo_target/ are included)
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    SENTINEL_HOST=0.0.0.0 \
    SENTINEL_PORT=8000 \
    SENTINEL_DATABASE_URL=sqlite:////data/llm_sentinel.db \
    SENTINEL_ALLOW_EXTERNAL_TARGETS=false

WORKDIR /app

# Create non-root user and persistent data directory
RUN groupadd --gid 10001 sentinel \
    && useradd --uid 10001 --gid 10001 --create-home --shell /usr/sbin/nologin sentinel \
    && mkdir -p /data \
    && chown -R sentinel:sentinel /app /data

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --upgrade pip && pip install -r /app/backend/requirements.txt

COPY --chown=sentinel:sentinel backend/app /app/backend/app
COPY --chown=sentinel:sentinel demo_target /app/demo_target

WORKDIR /app/backend
USER 10001:10001

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
