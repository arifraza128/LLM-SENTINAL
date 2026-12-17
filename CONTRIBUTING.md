# Contributing to LLM Sentinel

Thank you for your interest in contributing to **LLM Sentinel**.

## Ethical & Security Rules
- **Authorized targets only**: Never add code that scans third-party hosts without explicit authorization and strict SSRF destination validation.
- **Synthetic data only**: Never commit real API keys, credentials, or personal data. Use clearly labeled `SYNTHETIC_*` markers.
- **Safe test execution**: Never execute generated HTML, JavaScript, or code returned by a target model.
- **Honest detection**: Always distinguish `CONFIRMED_RULE_MATCH` from `HEURISTIC_INDICATOR` and never invent OWASP or MITRE ATLAS identifiers.

## Development Workflow
1. Fork and clone the repository.
2. Create a feature branch (`git checkout -b feat/your-module`).
3. Follow modular architecture conventions:
   - New testing modules belong in `backend/app/security_tests/` subclassing `BaseSecurityModule` and registered in `registry.py`.
   - Update `backend/app/mappings/` only with verified framework identifiers.
4. Run all checks before opening a pull request:
   ```powershell
   cd backend
   .\.venv\Scripts\python.exe -m pytest -v
   cd ..\frontend
   npm run build
   ```
5. Open a pull request describing the change, security rationale, and test coverage.
