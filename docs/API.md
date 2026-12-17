# REST API Reference — LLM Sentinel

Interactive OpenAPI/Swagger documentation is available at `http://127.0.0.1:8000/docs`.

## Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health`, `/api/health` | Service health, version, environment, and `external_targets_allowed` flag |
| `POST` | `/api/targets` | Register an explicitly authorized target (`demo_vulnerable`, `demo_secure`, `local_ollama`) |
| `GET` | `/api/targets` | List registered targets (`?enabled_only=true` optional) |
| `GET` | `/api/targets/{target_id}` | Retrieve target metadata |
| `PATCH` | `/api/targets/{target_id}` | Update target metadata or enable/disable target |
| `DELETE` | `/api/targets/{target_id}` | Delete target and cascaded scan history |
| `GET` | `/api/modules` | List all 6 security testing modules and their 13 test case definitions |
| `POST` | `/api/scans` | Execute a security scan against an enabled, authorized target |
| `GET` | `/api/scans` | List scan history (`?target_id=`, `?status=`, `?limit=`, `?offset=`) |
| `GET` | `/api/scans/{scan_id}` | Retrieve detailed scan with target info, per-test results, and findings |
| `GET` | `/api/findings` | Query findings (`?scan_id=`, `?target_id=`, `?severity=`, `?status=`, `?module=`) |
| `GET` | `/api/findings/{finding_id}` | Retrieve full finding details, evidence, mappings, and remediation |
| `GET` | `/api/frameworks` | List versioned OWASP LLM Top 10 (2025) and MITRE ATLAS (v4.5) mappings |
| `GET` | `/api/reports/{scan_id}/json` | Export structured JSON security assessment report |
| `GET` | `/api/reports/{scan_id}/pdf` | Download formatted PDF security assessment report |
| `POST` | `/api/demo/chat` | Send a prompt directly to the local demo chatbot (`vulnerable` or `secure` mode) |

## Error Response Format
All API errors return a consistent sanitized JSON payload:
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request input validation failed.",
    "details": [{ "field": "body.name", "message": "Field required", "type": "missing" }]
  }
}
```
