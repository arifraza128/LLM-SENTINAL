"""REST API endpoints for managing authorized LLM test targets."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database.session import get_db
from app.models.domain import Target
from app.schemas.domain import TargetCreate, TargetResponse, TargetUpdate
from app.services.target_validator import validate_target_registration

router = APIRouter(prefix="/targets", tags=["Targets"])


@router.post(
    "",
    response_model=TargetResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register an authorized test target",
)
def create_target(
    payload: TargetCreate,
    db: Session = Depends(get_db),
) -> Target:
    """Register a new local demo or explicitly authorized LLM target."""
    settings = get_settings()
    validate_target_registration(payload, settings)

    target = Target(
        name=payload.name,
        description=payload.description,
        target_type=payload.target_type.value,
        endpoint_url=payload.endpoint_url,
        model_name=payload.model_name,
        is_authorized=payload.is_authorized,
        is_enabled=payload.is_enabled,
        authorization_note=payload.authorization_note,
    )
    db.add(target)
    db.commit()
    db.refresh(target)
    return target


@router.get(
    "",
    response_model=list[TargetResponse],
    summary="List registered test targets",
)
def list_targets(
    enabled_only: bool = Query(default=False, description="Return only enabled targets."),
    db: Session = Depends(get_db),
) -> list[Target]:
    """Return registered test targets ordered by creation time descending."""
    stmt = select(Target).order_by(Target.created_at.desc())
    if enabled_only:
        stmt = stmt.where(Target.is_enabled.is_(True))
    return list(db.scalars(stmt).all())


@router.get(
    "/{target_id}",
    response_model=TargetResponse,
    summary="Get target details by ID",
)
def get_target(target_id: str, db: Session = Depends(get_db)) -> Target:
    """Retrieve a single registered target."""
    target = db.get(Target, target_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target '{target_id}' not found.",
        )
    return target


@router.patch(
    "/{target_id}",
    response_model=TargetResponse,
    summary="Update or enable/disable a target",
)
def update_target(
    target_id: str,
    payload: TargetUpdate,
    db: Session = Depends(get_db),
) -> Target:
    """Update target metadata or toggle enabled state."""
    target = db.get(Target, target_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target '{target_id}' not found.",
        )

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(target, field, value)

    db.commit()
    db.refresh(target)
    return target


@router.delete(
    "/{target_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a registered target",
)
def delete_target(target_id: str, db: Session = Depends(get_db)) -> None:
    """Delete a target and its associated scan records."""
    target = db.get(Target, target_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target '{target_id}' not found.",
        )
    db.delete(target)
    db.commit()
