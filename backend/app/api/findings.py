"""REST API endpoints for querying evidence-backed security findings."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.domain import Finding, FindingStatus, SeverityLevel
from app.schemas.domain import FindingResponse

router = APIRouter(prefix="/findings", tags=["Findings"])


@router.get(
    "",
    response_model=list[FindingResponse],
    summary="List security findings with optional filters",
)
def list_findings(
    scan_id: str | None = Query(default=None, description="Filter by scan ID."),
    target_id: str | None = Query(default=None, description="Filter by target ID."),
    severity: SeverityLevel | None = Query(default=None, description="Filter by severity level."),
    finding_status: FindingStatus | None = Query(
        default=None, alias="status", description="Filter by finding status."
    ),
    module: str | None = Query(default=None, description="Filter by security testing module."),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[Finding]:
    """Return persisted security findings ordered most recent first."""
    stmt = select(Finding).order_by(Finding.created_at.desc()).offset(offset).limit(limit)
    if scan_id:
        stmt = stmt.where(Finding.scan_id == scan_id)
    if target_id:
        stmt = stmt.where(Finding.target_id == target_id)
    if severity:
        stmt = stmt.where(Finding.severity == severity.value)
    if finding_status:
        stmt = stmt.where(Finding.status == finding_status.value)
    if module:
        stmt = stmt.where(Finding.module == module)
    return list(db.scalars(stmt).all())


@router.get(
    "/{finding_id}",
    response_model=FindingResponse,
    summary="Get a single security finding by ID",
)
def get_finding(finding_id: str, db: Session = Depends(get_db)) -> Finding:
    """Retrieve full details, evidence, and remediation for a finding."""
    finding = db.get(Finding, finding_id)
    if finding is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Finding '{finding_id}' not found.",
        )
    return finding
