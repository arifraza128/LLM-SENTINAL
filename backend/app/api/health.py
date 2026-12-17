"""Health and readiness endpoints for LLM Sentinel."""

from datetime import datetime, timezone

from fastapi import APIRouter
from pydantic import BaseModel

from app.config import get_settings

router = APIRouter(tags=["Health"])


class HealthResponse(BaseModel):
    """Schema for service health check responses."""

    status: str
    service: str
    version: str
    environment: str
    timestamp: str
    external_targets_allowed: bool


@router.get("/health", response_model=HealthResponse, summary="Service health check")
def health_check() -> HealthResponse:
    """Return service liveness, version, and security mode metadata."""
    settings = get_settings()
    return HealthResponse(
        status="healthy",
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
        timestamp=datetime.now(timezone.utc).isoformat(),
        external_targets_allowed=settings.allow_external_targets,
    )
