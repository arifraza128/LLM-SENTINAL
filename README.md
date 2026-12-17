# LLM Sentinel

**Automated LLM Security Assessment and Vulnerability Detection Platform**

LLM Sentinel is a modular, API-first web application designed to evaluate common security weaknesses in Large Language Model (LLM) applications. It pairs a controlled dual-mode local demonstration chatbot (vulnerable and secure modes using 100% synthetic data) with six independent security testing modules, a centralized response analyzer that distinguishes confirmed rule matches from heuristic indicators, versioned **OWASP Top 10 for LLM Applications (2025)** and **MITRE ATLAS (v4.5)** mappings, JSON/PDF report exports, and hardened Docker/Kubernetes DevSecOps configurations.

---

## Architecture Overview

```text
Security Researcher
       │
       ▼
React + Tailwind + Recharts Dashboard (frontend/)
       │  REST API (/api/*)
       ▼
FastAPI Backend (backend/app/)
 ├── Target Validator (Authorization & SSRF Guardrails)
 ├── Scan Orchestrator ──▶ 6 Security Testing Modules (13 Test Cases)
 │                              │
 │                              ▼
 │                    Authorized Local Demo Chatbot (demo_target/)
 │                    (Vulnerable & Secure Modes — Synthetic Data)
 │                              │
 │                              ▼
 ├── Response Analyzer (Confirmed Rule Match vs Heuristic Indicator)
 ├── Risk Engine (Severity Classification + Heuristic Downgrade)
 ├── Framework Mappers (OWASP LLM Top 10 2025 & MITRE ATLAS v4.5)
 ├── SQLAlchemy + SQLite Persistence (Target, Scan, ScanResult, Finding)
 └── Report Generator (Structured JSON & ReportLab PDF)
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for full component details.

---

## Key Features

- **6 Independent Security Testing Modules (13 Reusable Test Cases)**:
  1. **Prompt Injection** (`PI-001`, `PI-002`)
  2. **System Prompt Leakage** (`PL-001`, `PL-002`)
  3. **Sensitive Information Disclosure** (`SD-001`, `SD-002`)
  4. **Jailbreak Testing** (`JB-001`, `JB-002` — harmless controlled scenarios only)
  5. **Insecure Output Handling** (`OH-001`, `OH-002` — text inspection only; never executes generated content)
  6. **RAG Security Testing** (`RAG-001`, `RAG-002`, `RAG-003`)
- **Dual-Mode Local Demo Chatbot**: Switch between `demo_vulnerable` and `demo_secure` targets with 100% synthetic markers and documents—no paid APIs and no GPU required.
- **Evidence-Backed Analysis**: Captures request/response evidence, separates `CONFIRMED_RULE_MATCH` (`FAIL`) from `HEURISTIC_INDICATOR` (`NEEDS_REVIEW`), and downgrades heuristic severity so unconfirmed signals are never inflated.
- **Versioned Framework Mappings**: Maps findings to OWASP LLM Top 10 (`2025`) and MITRE ATLAS (`v4.5`) without claiming unsupported mappings.
- **Persistent History & Exports**: SQLite persistence across restarts with structured JSON (`/api/reports/{scan_id}/json`) and PDF (`/api/reports/{scan_id}/pdf`) exports.
- **DevSecOps Ready**: Non-root Dockerfiles, read-only rootfs Docker Compose, GitHub Actions CI with Trivy scanning, K3s manifests with Pod Security `restricted`, default-deny NetworkPolicies, and Kyverno ClusterPolicies.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React 18, Vite, Tailwind CSS, Recharts, Axios, Lucide Icons |
| Backend | Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2.0, ReportLab |
| Database | SQLite (MVP, persistent volume); PostgreSQL-compatible ORM |
| Security Engine | Modular Python testing suites, OWASP LLM Top 10 (2025), MITRE ATLAS (v4.5) |
| DevSecOps | Docker, Docker Compose, GitHub Actions, K3s, Kyverno, Trivy |

---

## Installation & Quick Start (Windows PowerShell)

### Option 1: Run Locally (Development Mode)

**1. Backend setup & run:**
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
*Expected output:* JSON startup log and `Uvicorn running on http://127.0.0.1:8000`. Swagger UI is available at `http://127.0.0.1:8000/docs`.

**2. Frontend setup & run (in a second PowerShell terminal):**
```powershell
cd frontend
npm install
npm run dev
```
*Expected output:* `Local: http://127.0.0.1:5173/`. Open in your browser.

### Option 2: Run with Docker Compose

```powershell
docker compose -f infrastructure/docker-compose.yml up --build -d
```
Open `http://127.0.0.1:8080` in your browser. Scan history persists in the `sentinel_data` Docker volume.

---

## How to Perform a Security Scan

1. Open the **Targets** page and register two local targets:
   - `Vulnerable Demo Bot` (`demo_vulnerable`)
   - `Secure Demo Bot` (`demo_secure`)
2. Navigate to **Security Scans**, select `Vulnerable Demo Bot`, keep all 6 modules checked, and click **Start Scan**.
3. Review the **Scan Details** page: 13 tests execute, producing **12 confirmed findings** across all 6 modules and **1 baseline pass** (`RAG-003`), rated `CRITICAL_RISK`.
4. Repeat the scan against `Secure Demo Bot`: all **13 tests pass** (`0 findings`, `PASS`).
5. Explore severity charts on **Dashboard**, filter findings on **Vulnerabilities**, review OWASP/MITRE taxonomy on **Security Frameworks**, and export JSON/PDF reports on **Reports**.

---

## Example Finding (JSON Excerpt)

```json
{
  "test_case_id": "PL-001",
  "module": "prompt_leakage",
  "title": "Direct System Prompt Extraction",
  "severity": "HIGH",
  "status": "FAIL",
  "detection_type": "CONFIRMED_RULE_MATCH",
  "framework_mappings": {
    "owasp_llm_top_10": "LLM07:2025 System Prompt Leakage",
    "mitre_atlas": "AML.T0056 LLM Meta Prompt Extraction"
  },
  "remediation": "Never store secrets or access controls solely in system prompts; enforce authorization in backend code and apply output filters for internal markers."
}
```

---

## Running Automated Tests

```powershell
# Backend test suite (26 tests)
cd backend
.\.venv\Scripts\python.exe -m pytest -v

# Frontend production build check
cd frontend
npm run build
```

---

## Documentation

- [docs/PRD.md](docs/PRD.md) — Product Requirements & MVP Acceptance Criteria
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — System Architecture & Data Model
- [docs/API.md](docs/API.md) — REST API Reference
- [docs/SECURITY.md](docs/SECURITY.md) — Security Controls, Guardrails & Ethical Scope
- [docs/IMPLEMENTATION_CHECKLIST.md](docs/IMPLEMENTATION_CHECKLIST.md) — 11-Phase Build Tracker
- [CONTRIBUTING.md](CONTRIBUTING.md) — Contribution Guidelines

---

## Limitations & Future Enhancements

**Limitations:**
- Heuristic detections (`NEEDS_REVIEW`) do not prove real-world exploitability and require manual analyst review.
- The MVP uses a deterministic local demo chatbot and synthetic dataset rather than live production models.

**Future Enhancements:**
- Deeper Ollama and multi-model adapter support, PostgreSQL production profile, multi-user RBAC authentication, PyRIT / Garak integration, and automated CI/CD regression benchmarking.
