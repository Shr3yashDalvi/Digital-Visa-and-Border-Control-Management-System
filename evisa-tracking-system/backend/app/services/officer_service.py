"""
Airport officer verification and entry/exit recording logic.
"""

from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.models.entry_exit import EntryExitRecord, EntryExitType
from app.models.user import User
from app.models.visa_application import ApplicationStatus, VisaApplication
from app.models.visa_code import VisaCode, VisaCodeStatus
from app.schemas.officer import (
    EntryExitRecordResponse,
    OfficerVerificationResponse,
    RecordEntryExitRequest,
)


def _is_visa_expired(visa_code: VisaCode, application: VisaApplication) -> bool:
    """Check if visa code or application has expired."""
    if visa_code.expires_at and visa_code.expires_at.date() <= date.today():
        return True

    if application.expiry_date and application.expiry_date < date.today():
        return True

    return False


def _get_visa_code_with_details(db: Session, code: str) -> VisaCode:
    """Load visa code with application and traveller."""
    visa_code = (
        db.query(VisaCode)
        .options(
            joinedload(VisaCode.application).joinedload(VisaApplication.user),
        )
        .filter(VisaCode.code == code)
        .first()
    )

    if not visa_code:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Visa code not found",
        )

    return visa_code


def _get_latest_record(db: Session, user_id: int) -> EntryExitRecord | None:
    """Return the traveller's most recent entry/exit record."""
    return (
        db.query(EntryExitRecord)
        .filter(EntryExitRecord.user_id == user_id)
        .order_by(EntryExitRecord.recorded_at.desc())
        .first()
    )


def _current_stay_status(latest_record: EntryExitRecord | None) -> str:
    """
    Determine if traveller is currently inside the country.

    - Last record ENTRY → INSIDE
    - Last record EXIT or no records → OUTSIDE
    """
    if latest_record and latest_record.type == EntryExitType.ENTRY:
        return "INSIDE"
    return "OUTSIDE"


def verify_visa_code(db: Session, code: str) -> OfficerVerificationResponse:
    """
    Verify a 6-digit visa code for airport entry.

    Checks:
    1. Code exists
    2. Code is ACTIVE
    3. Code/application is not expired
    4. Application status is ACTIVE
    """
    visa_code = _get_visa_code_with_details(db, code)
    application = visa_code.application
    traveller = application.user
    is_expired = _is_visa_expired(visa_code, application)

    entry_allowed = (
        visa_code.status == VisaCodeStatus.ACTIVE
        and application.application_status == ApplicationStatus.ACTIVE
        and not is_expired
    )

    reason = None
    if not entry_allowed:
        if application.application_status == ApplicationStatus.BLOCKED:
            reason = "Visa is blocked."
        elif visa_code.status == VisaCodeStatus.BLOCKED:
            reason = "Visa is blocked."
        elif (
            application.application_status == ApplicationStatus.EXPIRED
            or visa_code.status == VisaCodeStatus.EXPIRED
            or is_expired
        ):
            reason = "Visa has expired or has been force-stopped."
        elif visa_code.status != VisaCodeStatus.ACTIVE:
            reason = f"Visa code is {visa_code.status.value}"
        elif application.application_status != ApplicationStatus.ACTIVE:
            reason = f"Application status is {application.application_status.value}"
        else:
            reason = "Entry not permitted"

    return OfficerVerificationResponse(
        entry_allowed="Yes" if entry_allowed else "No",
        reason=reason,
        code=visa_code.code,
        code_status=visa_code.status,
        traveller_id=traveller.id,
        traveller={
            "id": traveller.id,
            "name": traveller.name,
            "email": traveller.email,
            "passport_number": traveller.passport_number,
            "nationality": traveller.nationality,
        },
        traveller_name=traveller.name,
        traveller_email=traveller.email,
        passport_number=traveller.passport_number,
        nationality=traveller.nationality,
        country=application.country,
        visa_type=application.visa_type,
        visa_status=application.application_status,
        issue_date=application.issue_date,
        expiry_date=application.expiry_date,
        is_expired=is_expired,
    )


def _build_record_response(record: EntryExitRecord) -> EntryExitRecordResponse:
    """Convert DB record to API response with stay status."""
    return EntryExitRecordResponse(
        id=record.id,
        user_id=record.user_id,
        visa_code_id=record.visa_code_id,
        type=record.type.value,
        country=record.country,
        airport=record.airport,
        recorded_by_officer_id=record.recorded_by_officer_id,
        recorded_at=record.recorded_at,
        current_stay_status="INSIDE" if record.type == EntryExitType.ENTRY else "OUTSIDE",
    )


def record_entry(
    db: Session,
    officer: User,
    record_data: RecordEntryExitRequest,
) -> EntryExitRecordResponse:
    """
    Record an airport ENTRY for a valid visa code.

    Rules:
    - Code must be valid (same checks as verification)
    - Traveller must not already be INSIDE (no open entry)
    """
    verification = verify_visa_code(db, record_data.code)
    if verification.entry_allowed != "Yes":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=verification.reason or "Entry is not allowed for this visa code",
        )

    visa_code = _get_visa_code_with_details(db, record_data.code)
    traveller_id = visa_code.application.user_id
    latest_record = _get_latest_record(db, traveller_id)

    if latest_record and latest_record.type == EntryExitType.ENTRY:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Traveller already has an active entry without exit",
        )

    entry_record = EntryExitRecord(
        user_id=traveller_id,
        visa_code_id=visa_code.id,
        type=EntryExitType.ENTRY,
        country=record_data.country,
        airport=record_data.airport,
        recorded_by_officer_id=officer.id,
    )

    db.add(entry_record)
    db.commit()
    db.refresh(entry_record)
    return _build_record_response(entry_record)


def record_exit(
    db: Session,
    officer: User,
    record_data: RecordEntryExitRequest,
) -> EntryExitRecordResponse:
    """
    Record an airport EXIT for a visa code.

    Rules:
    - Code must exist
    - Traveller must currently be INSIDE (last record is ENTRY)
    """
    visa_code = _get_visa_code_with_details(db, record_data.code)
    traveller_id = visa_code.application.user_id
    latest_record = _get_latest_record(db, traveller_id)

    if not latest_record or latest_record.type == EntryExitType.EXIT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active entry found. Cannot record exit.",
        )

    exit_record = EntryExitRecord(
        user_id=traveller_id,
        visa_code_id=visa_code.id,
        type=EntryExitType.EXIT,
        country=record_data.country,
        airport=record_data.airport,
        recorded_by_officer_id=officer.id,
    )

    db.add(exit_record)
    db.commit()
    db.refresh(exit_record)
    return _build_record_response(exit_record)
