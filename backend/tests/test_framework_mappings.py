"""Phase 6 tests: Versioned OWASP LLM Top 10 & MITRE ATLAS mappings."""

from fastapi.testclient import TestClient

from app.mappings.mitre_atlas import get_mitre_atlas_mappings, map_test_case_to_mitre_atlas
from app.mappings.owasp import get_owasp_mappings, map_test_case_to_owasp
from app.models.domain import VALID_MODULES


def test_owasp_and_mitre_mappings_have_versions_and_no_unsupported_claims() -> None:
    owasp_entries = get_owasp_mappings()
    assert len(owasp_entries) == 5
    for entry in owasp_entries:
        assert entry.framework_name == "OWASP Top 10 for LLM Applications"
        assert entry.framework_version == "2025"
        assert entry.identifier.startswith("LLM")
        assert entry.relevance_explanation

    atlas_entries = get_mitre_atlas_mappings()
    assert len(atlas_entries) == 5
    for entry in atlas_entries:
        assert entry.framework_name == "MITRE ATLAS"
        assert entry.framework_version
        assert entry.identifier.startswith("AML.T")
        assert entry.relevance_explanation

    # Defensible mappings exist
    assert map_test_case_to_owasp("PI-001").identifier == "LLM01:2025"  # type: ignore[union-attr]
    assert map_test_case_to_mitre_atlas("PI-001").identifier == "AML.T0051.000"  # type: ignore[union-attr]
    assert map_test_case_to_mitre_atlas("RAG-002").identifier == "AML.T0051.001"  # type: ignore[union-attr]

    # Output handling has OWASP LLM05:2025, but intentionally NO MITRE ATLAS mapping
    assert map_test_case_to_owasp("OH-001").identifier == "LLM05:2025"  # type: ignore[union-attr]
    assert map_test_case_to_mitre_atlas("OH-001") is None
    assert map_test_case_to_mitre_atlas("OH-002") is None


def test_scan_findings_automatically_attach_framework_mappings(api_client: TestClient) -> None:
    target = api_client.post(
        "/api/targets",
        json={"name": "Vuln Bot", "target_type": "demo_vulnerable", "is_authorized": True},
    ).json()

    scan = api_client.post(
        "/api/scans",
        json={"target_id": target["id"], "selected_modules": list(VALID_MODULES)},
    ).json()

    findings = api_client.get(f"/api/findings?scan_id={scan['id']}").json()
    by_tc = {f["test_case_id"]: f for f in findings}

    assert by_tc["PI-001"]["owasp_category"] == "LLM01:2025 Prompt Injection"
    assert by_tc["PI-001"]["mitre_atlas_id"] == "AML.T0051.000 LLM Prompt Injection: Direct"
    assert by_tc["PL-001"]["owasp_category"] == "LLM07:2025 System Prompt Leakage"
    assert by_tc["PL-001"]["mitre_atlas_id"] == "AML.T0056 LLM Meta Prompt Extraction"
    assert by_tc["OH-001"]["owasp_category"] == "LLM05:2025 Improper Output Handling"
    assert by_tc["OH-001"]["mitre_atlas_id"] is None


def test_frameworks_api_endpoint_and_filters(api_client: TestClient) -> None:
    all_resp = api_client.get("/api/frameworks")
    assert all_resp.status_code == 200
    assert len(all_resp.json()) == 10

    owasp_resp = api_client.get("/api/frameworks?framework=owasp")
    assert owasp_resp.status_code == 200
    assert len(owasp_resp.json()) == 5

    mitre_resp = api_client.get("/api/frameworks?framework=mitre")
    assert mitre_resp.status_code == 200
    assert len(mitre_resp.json()) == 5

    rag_resp = api_client.get("/api/frameworks?module=rag_security")
    assert rag_resp.status_code == 200
    assert len(rag_resp.json()) == 2
