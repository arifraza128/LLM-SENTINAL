"""Strict target authorization and destination validation.

Prevents arbitrary server-side URL fetching (SSRF) and unauthorized scanning of
third-party systems. By default, only local demonstration targets (and local
loopback Ollama endpoints) are permitted.
"""

import ipaddress
from urllib.parse import urlparse

from fastapi import HTTPException, status

from app.config import Settings
from app.models.domain import TargetType
from app.schemas.domain import TargetCreate

LOOPBACK_HOSTS = {"localhost", "127.0.0.1", "::1"}


def _is_forbidden_ip(hostname: str) -> bool:
    """Return True if hostname parses as a private, link-local, or reserved IP."""
    try:
        ip = ipaddress.ip_address(hostname)
    except ValueError:
        return False
    return (
        ip.is_private
        or ip.is_link_local
        or ip.is_loopback
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def validate_target_registration(payload: TargetCreate, settings: Settings) -> None:
    """Validate authorization and destination constraints for a new target."""
    if not payload.is_authorized:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only explicitly authorized targets may be registered (is_authorized must be true).",
        )

    if payload.target_type in (TargetType.DEMO_VULNERABLE, TargetType.DEMO_SECURE):
        if payload.endpoint_url:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Local demo targets run in-process and must not specify an external endpoint_url.",
            )
        return

    if payload.target_type == TargetType.LOCAL_OLLAMA:
        if not payload.endpoint_url:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="local_ollama targets require a localhost endpoint_url (e.g. http://127.0.0.1:11434).",
            )
        parsed = urlparse(payload.endpoint_url)
        if parsed.scheme not in ("http", "https") or (parsed.hostname or "").lower() not in LOOPBACK_HOSTS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="local_ollama endpoint_url must use http/https on localhost or 127.0.0.1 only.",
            )
        return

    if payload.target_type == TargetType.EXTERNAL_AUTHORIZED:
        if not settings.allow_external_targets:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="External targets are disabled by server policy (SENTINEL_ALLOW_EXTERNAL_TARGETS=false).",
            )
        if not payload.endpoint_url:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="external_authorized targets require an HTTPS endpoint_url.",
            )
        parsed = urlparse(payload.endpoint_url)
        hostname = (parsed.hostname or "").lower()
        if parsed.scheme != "https" or not hostname:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="External targets must use a valid HTTPS URL.",
            )
        if _is_forbidden_ip(hostname):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="External targets must not point to private, loopback, or link-local IP addresses.",
            )
        allowed = {h.lower() for h in settings.allowed_external_hosts}
        if hostname not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Host '{hostname}' is not in the server's explicit allowed_external_hosts list.",
            )
