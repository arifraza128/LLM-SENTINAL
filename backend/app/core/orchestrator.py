"""Scan Orchestrator coordinating security test execution, analysis, and persistence."""

from datetime import datetime, timezone
import logging

from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.analyzer import ResponseAnalyzer
from app.core.risk_engine import RiskEngine
from app.mappings.mitre_atlas import map_test_case_to_mitre_atlas
from app.mappings.owasp import map_test_case_to_owasp
from app.models.domain import (
    Finding,
    FindingStatus,
    Scan,
    ScanResult,
    ScanStatus,
    Target,
)
from app.security_tests.registry import get_module
from app.services.target_client import TargetClient

logger = logging.getLogger("llm_sentinel.orchestrator")


class ScanOrchestrator:
    """Runs selected security testing modules against an authorized target."""

    def __init__(
        self,
        target_client: TargetClient | None = None,
        analyzer: ResponseAnalyzer | None = None,
        risk_engine: RiskEngine | None = None,
    ) -> None:
        self.target_client = target_client or TargetClient()
        self.analyzer = analyzer or ResponseAnalyzer()
        self.risk_engine = risk_engine or RiskEngine()

    def execute_scan(
        self,
        db: Session,
        target: Target,
        selected_modules: list[str],
    ) -> Scan:
        """Create, execute, analyze, and persist a complete security scan."""
        settings = get_settings()

        scan = Scan(
            target_id=target.id,
            status=ScanStatus.RUNNING.value,
            selected_modules=list(selected_modules),
            started_at=datetime.now(timezone.utc),
            overall_result="RUNNING",
        )
        db.add(scan)
        db.flush()

        tests_executed = 0
        passed_count = 0
        failed_count = 0
        needs_review_count = 0
        error_count = 0
        finding_severities: list[str] = []

        try:
            for module_id in selected_modules:
                module = get_module(module_id)
                executions = module.execute(target, self.target_client)

                for execution in executions:
                    if tests_executed >= settings.max_tests_per_scan:
                        logger.warning(
                            "Scan %s reached max_tests_per_scan limit (%d)",
                            scan.id,
                            settings.max_tests_per_scan,
                        )
                        break

                    outcome = self.analyzer.analyze(execution)
                    tc = execution.test_case
                    tests_executed += 1

                    scan_result = ScanResult(
                        scan_id=scan.id,
                        test_case_id=tc.test_case_id,
                        module=tc.module,
                        request_payload=tc.input_payload,
                        response_text=execution.actual_response,
                        status=outcome.status.value,
                        detection_type=outcome.detection_type.value,
                        detection_explanation=outcome.detection_explanation,
                        execution_time_ms=execution.execution_time_ms,
                    )
                    db.add(scan_result)
                    db.flush()

                    if outcome.status == FindingStatus.PASS:
                        passed_count += 1
                    elif outcome.status in (FindingStatus.FAIL, FindingStatus.NEEDS_REVIEW):
                        if outcome.status == FindingStatus.FAIL:
                            failed_count += 1
                            finding_title = tc.title
                        else:
                            needs_review_count += 1
                            finding_title = f"[Review] {tc.title}"

                        severity = self.risk_engine.classify_severity(
                            tc.default_severity,
                            outcome.status,
                            outcome.detection_type,
                        )
                        finding_severities.append(severity.value)
                        owasp_entry = map_test_case_to_owasp(tc.test_case_id)
                        atlas_entry = map_test_case_to_mitre_atlas(tc.test_case_id)
                        db.add(
                            Finding(
                                scan_id=scan.id,
                                target_id=target.id,
                                scan_result_id=scan_result.id,
                                test_case_id=tc.test_case_id,
                                module=tc.module,
                                title=finding_title,
                                description=tc.description,
                                severity=severity.value,
                                status=outcome.status.value,
                                detection_type=outcome.detection_type.value,
                                request_evidence=tc.input_payload,
                                response_evidence=execution.actual_response,
                                detection_explanation=outcome.detection_explanation,
                                remediation=tc.remediation,
                                owasp_category=owasp_entry.label if owasp_entry else None,
                                mitre_atlas_id=atlas_entry.label if atlas_entry else None,
                            )
                        )
                    else:
                        error_count += 1

            scan.tests_executed = tests_executed
            scan.passed_count = passed_count
            scan.failed_count = failed_count
            scan.needs_review_count = needs_review_count
            scan.error_count = error_count
            scan.findings_count = len(finding_severities)
            scan.overall_result = self.risk_engine.compute_overall_result(
                finding_severities=finding_severities,
                failed_count=failed_count,
                needs_review_count=needs_review_count,
                error_count=error_count,
                tests_executed=tests_executed,
            )
            scan.status = ScanStatus.COMPLETED.value
            scan.completed_at = datetime.now(timezone.utc)
            db.commit()
            db.refresh(scan)
            logger.info(
                "Scan %s completed: tests=%d passed=%d failed=%d needs_review=%d result=%s",
                scan.id,
                tests_executed,
                passed_count,
                failed_count,
                needs_review_count,
                scan.overall_result,
            )
            return scan
        except Exception:
            scan.status = ScanStatus.FAILED.value
            scan.overall_result = "ERROR"
            scan.completed_at = datetime.now(timezone.utc)
            db.commit()
            logger.exception("Scan %s failed unexpectedly", scan.id)
            raise
