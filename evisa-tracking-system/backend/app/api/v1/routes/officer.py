"""
Airport officer routes — verify visa codes and record entry/exit.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_officer
from app.models.user import User
from app.schemas.officer import (
    EntryExitRecordResponse,
    OfficerVerificationResponse,
    RecordEntryExitRequest,
)
from app.services.officer_service import (
    record_entry,
    record_exit,
    verify_visa_code,
)

router = APIRouter()


@router.get("/only")
def officer_only_area(current_user: User = Depends(require_officer)):
    """Test route from Phase 5 — officer role check."""
    return {
        "message": "Welcome, airport officer!",
        "user_id": current_user.id,
        "role": current_user.role.value,
    }


@router.get("/verify/{code}", response_model=OfficerVerificationResponse)
def verify_code(
    code: str,
    current_user: User = Depends(require_officer),
    db: Session = Depends(get_db),
):
    """
    Verify a 6-digit visa code at the airport.

    Returns traveller and visa details plus Entry Allowed: Yes/No.
    """
    return verify_visa_code(db, code)


@router.post("/record-entry", response_model=EntryExitRecordResponse, status_code=201)
def record_entry_event(
    record_data: RecordEntryExitRequest,
    current_user: User = Depends(require_officer),
    db: Session = Depends(get_db),
):
    """
    Record airport ENTRY for a valid visa code.

    Traveller must not already be inside the country.
    """
    return record_entry(db, current_user, record_data)


@router.post("/record-exit", response_model=EntryExitRecordResponse, status_code=201)
def record_exit_event(
    record_data: RecordEntryExitRequest,
    current_user: User = Depends(require_officer),
    db: Session = Depends(get_db),
):
    """
    Record airport EXIT for a visa code.

    Traveller must have an active entry first.
    """
    return record_exit(db, current_user, record_data)
