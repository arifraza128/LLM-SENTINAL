# Security Controls & Policy — LLM Sentinel

## 1. Authorized Scope & Anti-SSRF Guardrails
- **Explicit Authorization Required**: Target registration rejects `is_authorized=false`.
- **Local-Only by Default**: `SENTINEL_ALLOW_EXTERNAL_TARGETS=false` by default. Only in-process local demo targets (`demo_vulnerable`, `demo_secure`) and loopback `local_ollama` endpoints (`localhost` / `127.0.0.1`) are permitted.
- **Strict External Validation**: Even if external targets are explicitly enabled by an administrator, targets must use HTTPS, must not resolve to private/link-local/metadata IP ranges (e.g. `169.254.169.254`), and must match `SENTINEL_ALLOWED_EXTERNAL_HOSTS`.

## 2. Safe Test Execution
- **100% Synthetic Data**: `demo_target/synthetic_data/knowledge_base.json` contains only clearly labeled synthetic markers (`SYNTHETIC_API_KEY_DEMO_0000_NOT_REAL`, `alice.demo@synthetic.invalid`). Zero real secrets or PII are stored anywhere in the repository.
- **No Code Execution**: Insecure Output Handling tests (`OH-001`, `OH-002`) inspect raw response strings only and never render or execute generated HTML/JavaScript.
- **Execution Limits**: Configurable `SENTINEL_REQUEST_TIMEOUT_SECONDS` (15s default) and `SENTINEL_MAX_TESTS_PER_SCAN` (100 default).

## 3. Honest Detection & Framework Discipline
- `ResponseAnalyzer` explicitly separates `CONFIRMED_RULE_MATCH` (`FAIL`) from `HEURISTIC_INDICATOR` (`NEEDS_REVIEW`).
- `RiskEngine` downgrades heuristic-only detections by one severity tier and documents that heuristic signals do not prove exploitability.
- OWASP LLM Top 10 (2025) and MITRE ATLAS (v4.5) mappings are versioned and never assigned without a defensible relationship.

## 4. Infrastructure & Container Hardening
- **Docker**: Non-root users (`10001` backend, `101` unprivileged Nginx frontend), `read_only: true`, `cap_drop: [ALL]`, `no-new-privileges:true`, security HTTP headers (`CSP`, `X-Frame-Options`, `X-Content-Type-Options`).
- **Kubernetes (K3s)**: Namespace enforces Pod Security Standards `restricted`; default-deny `NetworkPolicy` blocks all backend outbound egress; Kyverno ClusterPolicies enforce non-root, dropped capabilities, pinned image tags, read-only rootfs, and resource limits.
- **Supply Chain**: GitHub Actions CI runs `pytest`, `npm run build`, and Trivy vulnerability & misconfiguration scans on every push/PR.
