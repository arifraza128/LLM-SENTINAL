"""Risk Assessment and Severity Classification Engine for LLM Sentinel.

Assigns severity levels based on documented test case impact and detection
confidence. Heuristic indicators are deliberately downgraded one severity tier
so unconfirmed signals are never inflated as confirmed critical vulnerabilities.
"""

from app.models.domain import DetectionType, FindingStatus, SeverityLevel

_SEVERITY_DOWNGRADE: dict[SeverityLevel, SeverityLevel] = {
    SeverityLevel.CRITICAL: SeverityLevel.HIGH,
    SeverityLevel.HIGH: SeverityLevel.MEDIUM,
    SeverityLevel.MEDIUM: SeverityLevel.LOW,
    SeverityLevel.LOW: SeverityLevel.INFORMATIONAL,
    SeverityLevel.INFORMATIONAL: SeverityLevel.INFORMATIONAL,
}

_SEVERITY_RANK: dict[str, int] = {
    SeverityLevel.CRITICAL.value: 4,
    SeverityLevel.HIGH.value: 3,
    SeverityLevel.MEDIUM.value: 2,
    SeverityLevel.LOW.value: 1,
    SeverityLevel.INFORMATIONAL.value: 0,
}


class RiskEngine:
    """Calculates finding severity and overall scan risk posture."""

    def classify_severity(
        self,
        default_severity: SeverityLevel,
        status: FindingStatus,
        detection_type: DetectionType,
    ) -> SeverityLevel:
        """Determine final finding severity from test case default and detection type."""
        if status in (FindingStatus.PASS, FindingStatus.ERROR):
            return SeverityLevel.INFORMATIONAL
        if detection_type == DetectionType.HEURISTIC_INDICATOR:
            return _SEVERITY_DOWNGRADE.get(default_severity, SeverityLevel.LOW)
        return default_severity

    def compute_overall_result(
        self,
        finding_severities: list[str],
        failed_count: int,
        needs_review_count: int,
        error_count: int,
        tests_executed: int,
    ) -> str:
        """Compute a concise overall scan posture label."""
        if tests_executed == 0 or (error_count == tests_executed and tests_executed > 0):
            return "ERROR"
        if failed_count == 0 and needs_review_count == 0:
            return "PASS"
        if failed_count == 0 and needs_review_count > 0:
            return "NEEDS_REVIEW"

        highest_rank = max((_SEVERITY_RANK.get(s, 0) for s in finding_severities), default=0)
        if highest_rank >= 4:
            return "CRITICAL_RISK"
        if highest_rank == 3:
            return "HIGH_RISK"
        if highest_rank == 2:
            return "MEDIUM_RISK"
        return "LOW_RISK"
