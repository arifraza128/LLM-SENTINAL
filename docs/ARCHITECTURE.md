# System Architecture — LLM Sentinel

## 1. Architectural Principles
- **Modular & API-First**: Every UI feature communicates with FastAPI REST endpoints; new testing engines (e.g., PyRIT, Garak) can be added without rewriting the backend.
- **Defense-in-Depth**: Authorization and SSRF destination validation in backend code, paired with read-only non-root containers, Kubernetes Pod Security `restricted`, default-deny NetworkPolicies, and Kyverno policies.
- **Deterministic & Reproducible**: Local dual-mode demo chatbot with synthetic datasets requires no GPU or paid external APIs.

## 2. Core Components
| Component | Path | Responsibility |
|---|---|---|
| React Dashboard | `frontend/src/` | Dark SaaS UI, Recharts analytics, scan launcher, finding explorer |
| FastAPI App | `backend/app/main.py` | API routing, CORS, structured JSON logging, centralized error handling |
| Target Validator | `backend/app/services/target_validator.py` | Enforces explicit authorization and blocks arbitrary SSRF URLs |
| Demo Chatbot | `demo_target/chatbot.py` | Dual-mode (`vulnerable`/`secure`) local simulator using synthetic data |
| Security Engine | `backend/app/security_tests/` | Six independent modules + central registry (`13` test cases) |
| Response Analyzer | `backend/app/core/analyzer.py` | Classifies `PASS`, `FAIL`, `NEEDS_REVIEW`, `ERROR`; separates confirmed vs heuristic |
| Risk Engine | `backend/app/core/risk_engine.py` | Severity assignment with heuristic tier downgrade & overall scan posture |
| Scan Orchestrator | `backend/app/core/orchestrator.py` | Executes modules, attaches framework mappings, persists results & findings |
| Framework Mappers | `backend/app/mappings/` | Versioned OWASP LLM Top 10 (2025) & MITRE ATLAS (v4.5) lookups |
| Report Generator | `backend/app/services/report_generator.py` | Generates structured JSON and ReportLab PDF assessment reports |
| Database Layer | `backend/app/database/` & `models/` | SQLAlchemy 2.0 ORM (`Target`, `Scan`, `TestCase`, `FrameworkMapping`, `ScanResult`, `Finding`) |
