"""REST API endpoints for executing and viewing security scans."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.orchestrator import ScanOrchestrator
from app.database.session import get_db
from app.models.domain import Scan, ScanStatus, Target
from app.schemas.domain import ScanCreate, ScanDetailResponse, ScanResponse

router = APIRouter(prefix="/scans", tags=["Scans"])


@router.post(
    "",
    response_model=ScanResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Execute a new security scan against an authorized target",
)
def create_scan(
    payload: ScanCreate,
    db: Session = Depends(get_db),
) -> Scan:
    """Validate target authorization, execute selected security modules, and persist results."""
    target = db.get(Target, payload.target_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target '{payload.target_id}' not found.",
        )
    if not target.is_authorized:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot scan an unauthorized target.",
        )
    if not target.is_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot scan a disabled target. Enable the target first.",
        )

    orchestrator = ScanOrchestrator()
    return orchestrator.execute_scan(
        db=db,
        target=target,
        selected_modules=list(payload.selected_modules),
    )


@router.get(
    "",
    response_model=list[ScanResponse],
    summary="List scan history",
)
def list_scans(
    target_id: str | None = Query(default=None, description="Filter scans by target ID."),
    scan_status: ScanStatus | None = Query(
        default=None, alias="status", description="Filter scans by execution status."
    ),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[Scan]:
    """Return persisted scan history ordered most recent first."""
    stmt = select(Scan).order_by(Scan.created_at.desc()).offset(offset).limit(limit)
    if target_id:
        stmt = stmt.where(Scan.target_id == target_id)
    if scan_status:
        stmt = stmt.where(Scan.status == scan_status.value)
    return list(db.scalars(stmt).all())


@router.get(
    "/{scan_id}",
    response_model=ScanDetailResponse,
    summary="Get detailed scan record including results and findings",
)
def get_scan(scan_id: str, db: Session = Depends(get_db)) -> Scan:
    """Retrieve a single scan with its target, results, and findings."""
    stmt = (
        select(Scan)
        .options(
            selectinload(Scan.target),
            selectinload(Scan.results),
            selectinload(Scan.findings),
        )
        .where(Scan.id == scan_id)
    )
    scan = db.scalars(stmt).first()
    if scan is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scan '{scan_id}' not found.",
        )
    return scan
