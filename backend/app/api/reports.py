"""REST API endpoints for exporting JSON and PDF security assessment reports."""

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database.session import get_db
from app.models.domain import Scan
from app.services.report_generator import build_json_report, build_pdf_report

router = APIRouter(prefix="/reports", tags=["Reports"])


def _load_scan_or_404(scan_id: str, db: Session) -> Scan:
    stmt = (
        select(Scan)
        .options(
            selectinload(Scan.target),
            selectinload(Scan.findings),
            selectinload(Scan.results),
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


@router.get(
    "/{scan_id}/json",
    summary="Export structured JSON security assessment report",
)
def export_json_report(scan_id: str, db: Session = Depends(get_db)) -> dict[str, Any]:
    """Return a complete structured JSON report for a completed scan."""
    scan = _load_scan_or_404(scan_id, db)
    return build_json_report(scan)


@router.get(
    "/{scan_id}/pdf",
    summary="Export PDF security assessment report",
)
def export_pdf_report(scan_id: str, db: Session = Depends(get_db)) -> Response:
    """Return a downloadable PDF security assessment report for a completed scan."""
    scan = _load_scan_or_404(scan_id, db)
    pdf_bytes = build_pdf_report(scan)
    filename = f"llm-sentinel-report-{scan.id[:8]}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
