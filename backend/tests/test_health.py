"""Phase 1 tests: FastAPI foundation, configuration, health, and error handling."""

from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app

client = TestClient(app)


def test_root_endpoint() -> None:
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "LLM Sentinel"
    assert data["docs"] == "/docs"
    assert data["health"] == "/health"
    assert "X-Request-ID" in response.headers


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "LLM Sentinel"
    assert data["version"] == "0.1.0"
    assert data["external_targets_allowed"] is False
    assert "timestamp" in data


def test_api_health_endpoint() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_openapi_swagger_available() -> None:
    response = client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    assert schema["info"]["title"] == "LLM Sentinel"
    assert "/health" in schema["paths"]


def test_not_found_returns_standard_error_shape() -> None:
    response = client.get("/api/nonexistent-endpoint")
    assert response.status_code == 404
    data = response.json()
    assert "error" in data
    assert data["error"]["code"] == "HTTP_ERROR"


def test_default_settings_are_safe() -> None:
    settings = Settings()
    assert settings.allow_external_targets is False
    assert settings.allowed_external_hosts == []
    assert settings.request_timeout_seconds == 15.0
    assert settings.max_tests_per_scan == 100
    assert get_settings().app_name == "LLM Sentinel"
