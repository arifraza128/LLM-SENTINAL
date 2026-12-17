"""Phase 8 tests: Structured JSON and PDF security report exports."""

from fastapi.testclient import TestClient

from app.models.domain import VALID_MODULES


def test_json_and_pdf_report_exports(api_client: TestClient) -> None:
    target = api_client.post(
        "/api/targets",
        json={
            "name": "Report Test Bot",
            "target_type": "demo_vulnerable",
            "is_authorized": True,
        },
    ).json()

    scan = api_client.post(
        "/api/scans",
        json={"target_id": target["id"], "selected_modules": list(VALID_MODULES)},
    ).json()

    # JSON report endpoint
    json_resp = api_client.get(f"/api/reports/{scan['id']}/json")
    assert json_resp.status_code == 200
    report = json_resp.json()
    assert report["project_name"] == "LLM Sentinel"
    assert report["scan_id"] == scan["id"]
    assert report["target"]["name"] == "Report Test Bot"
    assert report["summary"]["tests_executed"] == 13
    assert report["summary"]["findings_count"] == 12
    assert report["summary"]["findings_by_severity"]["CRITICAL"] >= 1
    assert len(report["findings"]) == 12
    assert len(report["limitations"]) >= 2

    # PDF report endpoint
    pdf_resp = api_client.get(f"/api/reports/{scan['id']}/pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert "attachment; filename=" in pdf_resp.headers["content-disposition"]
    assert pdf_resp.content.startswith(b"%PDF-")
    assert len(pdf_resp.content) > 1500

    # Nonexistent scan returns 404
    assert api_client.get("/api/reports/does-not-exist/json").status_code == 404
    assert api_client.get("/api/reports/does-not-exist/pdf").status_code == 404
