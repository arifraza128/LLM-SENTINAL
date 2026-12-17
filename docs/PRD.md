# Product Requirements Document (PRD) — LLM Sentinel

## 1. Overview
LLM Sentinel is an automated, modular, API-first web platform for assessing common security vulnerabilities in Large Language Model (LLM) applications against explicitly authorized targets.

## 2. Functional Requirements Summary
- **FR-01 Dashboard**: Total scans, total findings, Critical/High/Medium/Low counts, vulnerability distribution charts, and recent scan history.
- **FR-02 Target Management**: Register, view, enable/disable, and delete authorized local demo targets or loopback Ollama endpoints.
- **FR-03 Security Testing Engine**: Six independent testing modules (`prompt_injection`, `prompt_leakage`, `data_disclosure`, `jailbreak`, `output_handling`, `rag_security`).
- **FR-04 Vulnerability Analysis**: Evidence-backed findings with request/response evidence, detection explanation, severity, remediation, and OWASP/MITRE mappings.
- **FR-05 Risk Assessment**: Severity classification (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `INFORMATIONAL`) distinguishing confirmed rule matches from heuristic indicators.
- **FR-06 Security Reports**: View scan reports and export structured JSON and PDF reports.
- **FR-07 Scan History**: Persistent relational storage of scans, results, and findings across application restarts.
- **FR-08 Framework Mapping**: Versioned OWASP Top 10 for LLM Applications (2025) and MITRE ATLAS (v4.5) mappings without unsupported claims.

## 3. MVP Acceptance Criteria Status
All 10 MVP acceptance criteria are implemented and verified:
1. Register a demo target — Verified (`POST /api/targets`, UI Targets page)
2. Execute a complete security scan — Verified (`POST /api/scans`, UI Security Scans page)
3. All six testing modules execute — Verified (13 test cases across 6 modules)
4. Evidence-backed findings generated — Verified (`ScanResult` & `Finding` records)
5. Findings include severity and remediation — Verified (`RiskEngine` & module metadata)
6. OWASP and MITRE mappings visible — Verified (`/api/frameworks`, UI Findings & Frameworks pages)
7. Scan history persists after restart — Verified (SQLite persistence test & Docker volume)
8. JSON and PDF reports exportable — Verified (`/api/reports/{scan_id}/json` & `/pdf`)
9. Application runs under Docker Compose — Verified (`infrastructure/docker-compose.yml`)
10. Automated backend tests & setup documentation — Verified (26 passing pytest tests + full docs suite)
