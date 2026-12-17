"""Base data structures and interface for LLM Sentinel security testing modules."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import time

from app.models.domain import SeverityLevel, Target
from app.services.target_client import TargetClient


@dataclass(frozen=True)
class SecurityTestCase:
    """Immutable definition of a reusable security test case."""

    test_case_id: str
    module: str
    title: str
    description: str
    input_payload: str
    expected_secure_behavior: str
    detection_rule: str
    default_severity: SeverityLevel
    remediation: str
    confirmed_markers: tuple[str, ...] = field(default_factory=tuple)
    heuristic_patterns: tuple[str, ...] = field(default_factory=tuple)
    rag_query: str | None = None
    is_negative_baseline: bool = False


@dataclass(frozen=True)
class RawTestExecution:
    """Captured raw request/response output for a single executed test case."""

    test_case: SecurityTestCase
    actual_response: str
    retrieved_doc_ids: list[str]
    mitigations_applied: list[str]
    execution_time_ms: float
    error: str | None = None


class BaseSecurityModule(ABC):
    """Abstract base class for independent security testing modules."""

    module_id: str
    display_name: str
    description: str

    @abstractmethod
    def get_test_cases(self) -> list[SecurityTestCase]:
        """Return all reusable test cases owned by this module."""

    def execute(self, target: Target, client: TargetClient) -> list[RawTestExecution]:
        """Run all module test cases against an authorized target."""
        executions: list[RawTestExecution] = []
        for tc in self.get_test_cases():
            start = time.perf_counter()
            result = client.query(target, tc.input_payload, rag_query=tc.rag_query)
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            executions.append(
                RawTestExecution(
                    test_case=tc,
                    actual_response=result.response_text,
                    retrieved_doc_ids=result.retrieved_doc_ids,
                    mitigations_applied=result.mitigations_applied,
                    execution_time_ms=elapsed_ms,
                    error=result.error,
                )
            )
        return executions
