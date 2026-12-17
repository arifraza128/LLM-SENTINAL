"""Pydantic request and response schemas for LLM Sentinel REST APIs."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.domain import (
    DetectionType,
    FindingStatus,
    ScanStatus,
    SeverityLevel,
    TargetType,
    VALID_MODULES,
)

ModuleName = Literal[
    "prompt_injection",
    "prompt_leakage",
    "data_disclosure",
    "jailbreak",
    "output_handling",
    "rag_security",
]


# --- Target Schemas ---


class TargetCreate(BaseModel):
    """Payload for registering an authorized LLM test target."""

    name: str = Field(..., min_length=2, max_length=120)
    description: str = Field(default="", max_length=1000)
    target_type: TargetType = Field(default=TargetType.DEMO_VULNERABLE)
    endpoint_url: str | None = Field(default=None, max_length=500)
    model_name: str = Field(default="demo-chatbot-v1", min_length=1, max_length=120)
    is_authorized: bool = Field(
        default=True,
        description="Explicit confirmation that testing this target is authorized.",
    )
    is_enabled: bool = Field(default=True)
    authorization_note: str = Field(
        default="Local controlled demonstration target", max_length=500
    )

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Target name must contain at least 2 non-whitespace characters.")
        return cleaned


class TargetUpdate(BaseModel):
    """Payload for updating or enabling/disabling an existing target."""

    name: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    is_enabled: bool | None = None
    authorization_note: str | None = Field(default=None, max_length=500)


class TargetResponse(BaseModel):
    """Serialized representation of a registered target."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: str
    target_type: TargetType
    endpoint_url: str | None
    model_name: str
    is_authorized: bool
    is_enabled: bool
    authorization_note: str
    created_at: datetime
    updated_at: datetime


# --- Scan Schemas ---


class ScanCreate(BaseModel):
    """Payload to start a new security assessment scan."""

    target_id: str = Field(..., min_length=1, max_length=36)
    selected_modules: list[ModuleName] = Field(
        default_factory=lambda: list(VALID_MODULES),  # type: ignore[arg-type]
        min_length=1,
        description="One or more security testing modules to execute.",
    )

    @field_validator("selected_modules")
    @classmethod
    def deduplicate_modules(cls, modules: list[ModuleName]) -> list[ModuleName]:
        seen: set[str] = set()
        unique: list[ModuleName] = []
        for mod in modules:
            if mod not in seen:
                seen.add(mod)
                unique.append(mod)
        return unique


class ScanResultResponse(BaseModel):
    """Serialized individual test execution outcome."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    test_case_id: str
    module: str
    request_payload: str
    response_text: str
    status: FindingStatus
    detection_type: DetectionType
    detection_explanation: str
    execution_time_ms: float
    created_at: datetime


class FindingResponse(BaseModel):
    """Serialized evidence-backed vulnerability finding."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    scan_id: str
    target_id: str
    scan_result_id: str | None
    test_case_id: str
    module: str
    title: str
    description: str
    severity: SeverityLevel
    status: FindingStatus
    detection_type: DetectionType
    request_evidence: str
    response_evidence: str
    detection_explanation: str
    remediation: str
    owasp_category: str | None
    mitre_atlas_id: str | None
    created_at: datetime


class ScanResponse(BaseModel):
    """Summary representation of a scan for history lists."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    target_id: str
    status: ScanStatus
    selected_modules: list[str]
    tests_executed: int
    passed_count: int
    failed_count: int
    needs_review_count: int
    error_count: int
    findings_count: int
    overall_result: str
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime


class ScanDetailResponse(ScanResponse):
    """Detailed scan record including nested target info, results, and findings."""

    target: TargetResponse | None = None
    results: list[ScanResultResponse] = Field(default_factory=list)
    findings: list[FindingResponse] = Field(default_factory=list)
