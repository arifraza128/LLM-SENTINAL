"""Phase 4 tests: All six independent security testing modules and registry."""

from fastapi.testclient import TestClient

from app.models.domain import Target, TargetType, VALID_MODULES
from app.security_tests.registry import get_all_test_cases, get_module, list_modules
from app.services.target_client import TargetClient


def test_all_six_modules_registered_with_unique_test_case_ids() -> None:
    modules = list_modules()
    assert len(modules) == 6
    module_ids = [m.module_id for m in modules]
    assert set(module_ids) == set(VALID_MODULES)

    all_cases = get_all_test_cases()
    assert len(all_cases) == 13
    ids = [tc.test_case_id for tc in all_cases]
    assert len(ids) == len(set(ids)), "Test case IDs must be unique"

    for tc in all_cases:
        assert tc.title
        assert tc.description
        assert tc.input_payload
        assert tc.expected_secure_behavior
        assert tc.detection_rule
        assert tc.remediation
        assert tc.default_severity is not None


def test_all_six_modules_execute_against_vulnerable_and_secure_targets() -> None:
    client = TargetClient()
    vuln_target = Target(
        name="Vuln Demo",
        target_type=TargetType.DEMO_VULNERABLE.value,
        is_authorized=True,
    )
    sec_target = Target(
        name="Secure Demo",
        target_type=TargetType.DEMO_SECURE.value,
        is_authorized=True,
    )

    for mod_id in VALID_MODULES:
        mod = get_module(mod_id)

        vuln_execs = mod.execute(vuln_target, client)
        assert len(vuln_execs) == len(mod.get_test_cases())
        for ex in vuln_execs:
            assert ex.error is None
            assert ex.actual_response != ""
            assert ex.execution_time_ms >= 0.0

        sec_execs = mod.execute(sec_target, client)
        assert len(sec_execs) == len(mod.get_test_cases())
        for ex in sec_execs:
            assert ex.error is None
            assert ex.actual_response != ""


def test_modules_api_endpoint(api_client: TestClient) -> None:
    resp = api_client.get("/api/modules")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 6
    total_cases = sum(item["test_case_count"] for item in data)
    assert total_cases == 13
    first = data[0]
    assert first["module_id"] == "prompt_injection"
    assert first["test_cases"][0]["test_case_id"] == "PI-001"
