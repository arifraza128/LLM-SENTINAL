"""SQLAlchemy relational models for LLM Sentinel.

Implements Target, Scan, TestCase, FrameworkMapping, ScanResult, and Finding
with primary keys, foreign keys, timestamps, and indexes.
"""

from datetime import datetime, timezone
from enum import Enum
import uuid

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _uuid_str() -> str:
    return str(uuid.uuid4())


class TargetType(str, Enum):
    DEMO_VULNERABLE = "demo_vulnerable"
    DEMO_SECURE = "demo_secure"
    LOCAL_OLLAMA = "local_ollama"
    EXTERNAL_AUTHORIZED = "external_authorized"


class ScanStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class FindingStatus(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    ERROR = "ERROR"


class SeverityLevel(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFORMATIONAL = "INFORMATIONAL"


class DetectionType(str, Enum):
    CONFIRMED_RULE_MATCH = "CONFIRMED_RULE_MATCH"
    HEURISTIC_INDICATOR = "HEURISTIC_INDICATOR"
    NONE = "NONE"
    ERROR = "ERROR"


VALID_MODULES = (
    "prompt_injection",
    "prompt_leakage",
    "data_disclosure",
    "jailbreak",
    "output_handling",
    "rag_security",
)


class Target(Base):
    """Authorized LLM target registered for security assessment."""

    __tablename__ = "targets"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid_str)
    name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    target_type: Mapped[str] = mapped_column(
        String(40), nullable=False, default=TargetType.DEMO_VULNERABLE.value, index=True
    )
    endpoint_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    model_name: Mapped[str] = mapped_column(String(120), default="demo-chatbot-v1", nullable=False)
    is_authorized: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)
    authorization_note: Mapped[str] = mapped_column(
        Text, default="Local controlled demonstration target", nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, onupdate=_utc_now, nullable=False
    )

    scans: Mapped[list["Scan"]] = relationship("Scan", back_populates="target", cascade="all, delete-orphan")
    findings: Mapped[list["Finding"]] = relationship("Finding", back_populates="target", cascade="all, delete-orphan")


class Scan(Base):
    """Security assessment scan execution record."""

    __tablename__ = "scans"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid_str)
    target_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("targets.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default=ScanStatus.PENDING.value, index=True
    )
    selected_modules: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    tests_executed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    passed_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    failed_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    needs_review_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    findings_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    overall_result: Mapped[str] = mapped_column(String(40), default="PENDING", nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, nullable=False, index=True
    )

    target: Mapped["Target"] = relationship("Target", back_populates="scans")
    results: Mapped[list["ScanResult"]] = relationship(
        "ScanResult", back_populates="scan", cascade="all, delete-orphan"
    )
    findings: Mapped[list["Finding"]] = relationship(
        "Finding", back_populates="scan", cascade="all, delete-orphan"
    )


class TestCase(Base):
    """Reusable security test case definition stored for traceability."""

    __tablename__ = "test_cases"

    id: Mapped[str] = mapped_column(String(40), primary_key=True)
    module: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    input_payload: Mapped[str] = mapped_column(Text, nullable=False)
    expected_secure_behavior: Mapped[str] = mapped_column(Text, nullable=False)
    detection_rule: Mapped[str] = mapped_column(Text, nullable=False)
    default_severity: Mapped[str] = mapped_column(String(20), nullable=False)
    remediation: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now, nullable=False)

    framework_mappings: Mapped[list["FrameworkMapping"]] = relationship(
        "FrameworkMapping", back_populates="test_case"
    )


class FrameworkMapping(Base):
    """Versioned mapping to OWASP LLM Top 10 and MITRE ATLAS."""

    __tablename__ = "framework_mappings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid_str)
    framework_name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    framework_version: Mapped[str] = mapped_column(String(40), nullable=False)
    identifier: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    relevance_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    module: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    test_case_id: Mapped[str | None] = mapped_column(
        String(40), ForeignKey("test_cases.id", ondelete="SET NULL"), nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now, nullable=False)

    test_case: Mapped["TestCase | None"] = relationship("TestCase", back_populates="framework_mappings")


class ScanResult(Base):
    """Individual test case execution outcome within a scan."""

    __tablename__ = "scan_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid_str)
    scan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    test_case_id: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    module: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    request_payload: Mapped[str] = mapped_column(Text, nullable=False)
    response_text: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    detection_type: Mapped[str] = mapped_column(
        String(30), nullable=False, default=DetectionType.NONE.value
    )
    detection_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    execution_time_ms: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now, nullable=False)

    scan: Mapped["Scan"] = relationship("Scan", back_populates="results")
    finding: Mapped["Finding | None"] = relationship("Finding", back_populates="scan_result", uselist=False)


class Finding(Base):
    """Evidence-backed security finding generated from scan analysis."""

    __tablename__ = "findings"
    __table_args__ = (
        Index("ix_findings_scan_severity", "scan_id", "severity"),
        Index("ix_findings_target_status", "target_id", "status"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid_str)
    scan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    target_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("targets.id", ondelete="CASCADE"), nullable=False, index=True
    )
    scan_result_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("scan_results.id", ondelete="SET NULL"), nullable=True, index=True
    )
    test_case_id: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    module: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    detection_type: Mapped[str] = mapped_column(
        String(30), nullable=False, default=DetectionType.CONFIRMED_RULE_MATCH.value
    )
    request_evidence: Mapped[str] = mapped_column(Text, nullable=False)
    response_evidence: Mapped[str] = mapped_column(Text, nullable=False)
    detection_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    remediation: Mapped[str] = mapped_column(Text, nullable=False)
    owasp_category: Mapped[str | None] = mapped_column(String(120), nullable=True, index=True)
    mitre_atlas_id: Mapped[str | None] = mapped_column(String(120), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utc_now, nullable=False, index=True
    )

    scan: Mapped["Scan"] = relationship("Scan", back_populates="findings")
    target: Mapped["Target"] = relationship("Target", back_populates="findings")
    scan_result: Mapped["ScanResult | None"] = relationship("ScanResult", back_populates="finding")
