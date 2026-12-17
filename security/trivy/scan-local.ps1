# Local Trivy Security Scanning Helper (Windows PowerShell)
# Requires Trivy CLI: https://trivy.dev/

param(
    [switch]$ScanImages
)

Write-Host "=== 1. Scanning repository dependencies & secrets (Trivy fs) ===" -ForegroundColor Cyan
trivy fs --config security/trivy/trivy.yaml .

Write-Host "`n=== 2. Scanning Dockerfiles & Kubernetes manifests (Trivy config) ===" -ForegroundColor Cyan
trivy config --config security/trivy/trivy.yaml .

if ($ScanImages) {
    Write-Host "`n=== 3. Scanning local Docker images (Trivy image) ===" -ForegroundColor Cyan
    trivy image --config security/trivy/trivy.yaml llm-sentinel-backend:local
    trivy image --config security/trivy/trivy.yaml llm-sentinel-frontend:local
}
