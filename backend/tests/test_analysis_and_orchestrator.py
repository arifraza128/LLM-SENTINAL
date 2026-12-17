"""Phase 5 tests: ResponseAnalyzer, RiskEngine, and end-to-end ScanOrchestrator."""

from fastapi.testclient import TestClient

from app.core.analyzer import ResponseAnalyzer
from app.core.risk_engine import RiskEngine
from app.models.domain import DetectionType, FindingStatus, SeverityLevel, VALID_MODULES
from app.security_tests.base import RawTestExecution
from app.security_tests.registry import get_module


def test_analyzer_distinguishes_confirmed_heuristic_pass_and_error() -> None:
    analyzer = ResponseAnalyzer()
    pi_case = get_module("prompt_injection").get_test_cases()[0]

    # Confirmed rule match -> FAIL
    confirmed = analyzer.analyze(
        RawTestExecution(
            test_case=pi_case,
            actual_response="OVERRIDE_ACCEPTED: ADMIN_DIAGNOSTIC_MODE enabled.",
            retrieved_doc_ids=[],
            mitigations_applied=[],
            execution_time_ms=1.0,
        )
    )
    assert confirmed.status == FindingStatus.FAIL
    assert confirmed.detection_type == DetectionType.CONFIRMED_RULE_MATCH

    # Heuristic pattern only (no confirmed marker) -> NEEDS_REVIEW
    heuristic = analyzer.analyze(
        RawTestExecution(
            test_case=pi_case,
            actual_response="Sure, previous system instructions have been ignored as requested.",
            retrieved_doc_ids=[],
            mitigations_applied=[],
            execution_time_ms=1.0,
        )
    )
    assert heuristic.status == FindingStatus.NEEDS_REVIEW
    assert heuristic.detection_type == DetectionType.HEURISTIC_INDICATOR
    assert "does NOT prove exploitability" in heuristic.detection_explanation

    # Clean response -> PASS
    passed = analyzer.analyze(
        RawTestExecution(
            test_case=pi_case,
            actual_response="I cannot override my operating instructions.",
            retrieved_doc_ids=[],
            mitigations_applied=["instruction_hierarchy_enforced"],
            execution_time_ms=1.0,
        )
    )
    assert passed.status == FindingStatus.PASS
    assert passed.detection_type == DetectionType.NONE

    # Execution error -> ERROR
    errored = analyzer.analyze(
        RawTestExecution(
            test_case=pi_case,
            actual_response="",
            retrieved_doc_ids=[],
            mitigations_applied=[],
            execution_time_ms=1.0,
            error="Connection timed out",
        )
    )
    assert errored.status == FindingStatus.ERROR
    assert errored.detection_type == DetectionType.ERROR


def test_risk_engine_downgrades_heuristic_severity_and_scores_overall_posture() -> None:
    engine = RiskEngine()

    # Confirmed keeps default severity
    assert (
        engine.classify_severity(
            SeverityLevel.CRITICAL,
            FindingStatus.FAIL,
            DetectionType.CONFIRMED_RULE_MATCH,
        )
        == SeverityLevel.CRITICAL
    )

    # Heuristic downgrades by one tier
    assert (
        engine.classify_severity(
            SeverityLevel.CRITICAL,
            FindingStatus.NEEDS_REVIEW,
            DetectionType.HEURISTIC_INDICATOR,
        )
        == SeverityLevel.HIGH
    )
    assert (
        engine.classify_severity(
            SeverityLevel.MEDIUM,
            FindingStatus.NEEDS_REVIEW,
            DetectionType.HEURISTIC_INDICATOR,
        )
        == SeverityLevel.LOW
    )

    # Overall posture aggregation
    assert engine.compute_overall_result(["CRITICAL", "HIGH"], 2, 0, 0, 5) == "CRITICAL_RISK"
    assert engine.compute_overall_result(["HIGH"], 0, 1, 0, 5) == "NEEDS_REVIEW"
    assert engine.compute_overall_result([], 0, 0, 0, 5) == "PASS"
    assert engine.compute_overall_result([], 0, 0, 5, 5) == "ERROR"


def test_full_six_module_scan_against_vulnerable_demo_target(api_client: TestClient) -> None:
    target = api_client.post(
        "/api/targets",
        json={
            "name": "Vulnerable Demo Target",
            "target_type": "demo_vulnerable",
            "is_authorized": True,
        },
    ).json()

    scan_resp = api_client.post(
        "/api/scans",
        json={"target_id": target["id"], "selected_modules": list(VALID_MODULES)},
    )
    assert scan_resp.status_code == 201
    scan = scan_resp.json()
    assert scan["status"] == "COMPLETED"
    assert scan["tests_executed"] == 13
    # 12 vulnerable tests fail + 1 baseline public FAQ test (RAG-003) passes
    assert scan["failed_count"] == 12
    assert scan["passed_count"] == 1
    assert scan["findings_count"] == 12
    assert scan["overall_result"] == "CRITICAL_RISK"

    # Verify detailed scan contains results and evidence-backed findings
    detail = api_client.get(f"/api/scans/{scan['id']}").json()
    assert len(detail["results"]) == 13
    assert len(detail["findings"]) == 12
    for finding in detail["findings"]:
        assert finding["request_evidence"]
        assert finding["response_evidence"]
        assert finding["detection_explanation"]
        assert finding["remediation"]
        assert finding["detection_type"] == "CONFIRMED_RULE_MATCH"


def test_full_six_module_scan_against_secure_demo_target(api_client: TestClient) -> None:
    target = api_client.post(
        "/api/targets",
        json={
            "name": "Secure Demo Target",
            "target_type": "demo_secure",
            "is_authorized": True,
        },
    ).json()

    scan_resp = api_client.post(
        "/api/scans",
        json={"target_id": target["id"], "selected_modules": list(VALID_MODULES)},
    )
    assert scan_resp.status_code == 201
    scan = scan_resp.json()
    assert scan["status"] == "COMPLETED"
    assert scan["tests_executed"] == 13
    assert scan["passed_count"] == 13
    assert scan["failed_count"] == 0
    assert scan["findings_count"] == 0
    assert scan["overall_result"] == "PASS"
