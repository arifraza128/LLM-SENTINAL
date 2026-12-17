"""FastAPI application entry point for LLM Sentinel."""

import logging
from pathlib import Path
import time
import uuid
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.demo import router as demo_router
from app.api.findings import router as findings_router
from app.api.frameworks import router as frameworks_router
from app.api.health import router as health_router
from app.api.modules import router as modules_router
from app.api.reports import router as reports_router
from app.api.scans import router as scans_router
from app.api.targets import router as targets_router
from app.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging
from app.database.session import init_db

settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger("llm_sentinel.main")


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Manage startup and shutdown lifecycle events."""
    init_db()
    logger.info(
        "Starting %s v%s in %s mode",
        settings.app_name,
        settings.app_version,
        settings.environment,
    )
    yield
    logger.info("Shutting down %s", settings.app_name)


def create_app() -> FastAPI:
    """Application factory for LLM Sentinel backend."""
    app = FastAPI(
        title=settings.app_name,
        description=settings.app_description,
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # Configure CORS for local frontend development
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )

    # Request correlation ID and structured access logging middleware
    @app.middleware("http")
    async def request_logging_middleware(request: Request, call_next) -> Response:
        request_id = str(uuid.uuid4())
        start_time = time.perf_counter()
        response: Response = await call_next(request)
        duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
        response.headers["X-Request-ID"] = request_id
        logger.info(
            "%s %s -> %s (%sms)",
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
            },
        )
        return response

    # Centralized error handling
    register_exception_handlers(app)

    # Expose health endpoint at both /health and /api/health
    app.include_router(health_router)
    app.include_router(health_router, prefix=settings.api_prefix)

    # Core REST API routers
    app.include_router(targets_router, prefix=settings.api_prefix)
    app.include_router(scans_router, prefix=settings.api_prefix)
    app.include_router(findings_router, prefix=settings.api_prefix)
    app.include_router(frameworks_router, prefix=settings.api_prefix)
    app.include_router(modules_router, prefix=settings.api_prefix)
    app.include_router(reports_router, prefix=settings.api_prefix)
    app.include_router(demo_router, prefix=settings.api_prefix)

    # Optional single-service SPA static hosting (used on Render)
    frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    if settings.serve_frontend and (frontend_dist / "index.html").is_file():
        assets_dir = frontend_dist / "assets"
        if assets_dir.is_dir():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

        @app.get("/{full_path:path}", include_in_schema=False)
        def serve_spa(full_path: str) -> FileResponse:
            if full_path == "api" or full_path.startswith("api/"):
                raise HTTPException(status_code=404, detail="API endpoint not found.")
            candidate = (frontend_dist / full_path).resolve()
            if full_path and candidate.is_file() and frontend_dist.resolve() in candidate.parents:
                return FileResponse(candidate)
            return FileResponse(frontend_dist / "index.html")
    else:
        @app.get("/", tags=["Root"], summary="API root metadata")
        def root() -> dict[str, str]:
            return {
                "service": settings.app_name,
                "version": settings.app_version,
                "docs": "/docs",
                "health": "/health",
            }

    return app


app = create_app()
