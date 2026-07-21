"""
Entry/exit history business logic.
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.models.entry_exit import EntryExitRecord, EntryExitType
from app.models.user import User, UserRole
from app.schemas.entry_exit import EntryExitHistoryItem, EntryExitHistoryResponse


def _current_stay_status(records: list[EntryExitRecord]) -> str:
    """Determine stay status from the most recent record."""
    if records and records[0].type == EntryExitType.ENTRY:
        return "INSIDE"
    return "OUTSIDE"


def _to_history_item(record: EntryExitRecord, show_traveller_name: bool) -> EntryExitHistoryItem:
    """Convert a database record to a history response item."""
    return EntryExitHistoryItem(
        id=record.id,
        user_id=record.user_id,
        traveller_name=record.user.name if show_traveller_name else None,
        visa_code_id=record.visa_code_id,
        visa_code=record.visa_code.code if record.visa_code else None,
        type=record.type.value,
        country=record.country,
        airport=record.airport,
        recorded_by_officer_id=record.recorded_by_officer_id,
        officer_name=(
            record.recorded_by_officer.name if record.recorded_by_officer else None
        ),
        recorded_at=record.recorded_at,
    )


def get_entry_exit_history(
    db: Session,
    current_user: User,
    user_id: int | None = None,
) -> EntryExitHistoryResponse:
    """
    Return entry/exit history based on user role.

    - Traveller: only own records
    - Admin / Officer: all records, or filtered by user_id when provided
    """
    query = (
        db.query(EntryExitRecord)
        .options(
            joinedload(EntryExitRecord.user),
            joinedload(EntryExitRecord.visa_code),
            joinedload(EntryExitRecord.recorded_by_officer),
        )
        .order_by(EntryExitRecord.recorded_at.desc())
    )

    show_traveller_name = current_user.role in {UserRole.ADMIN, UserRole.OFFICER}

    if current_user.role == UserRole.TRAVELLER:
        if user_id is not None and user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Travellers can only view their own travel history.",
            )
        query = query.filter(EntryExitRecord.user_id == current_user.id)
    elif user_id is not None:
        query = query.filter(EntryExitRecord.user_id == user_id)

    records = query.all()

    # Stay status is meaningful when viewing one traveller's records
    if current_user.role == UserRole.TRAVELLER or user_id is not None:
        status_records = records
    else:
        status_records = []

    return EntryExitHistoryResponse(
        current_stay_status=_current_stay_status(status_records),
        total_records=len(records),
        records=[
            _to_history_item(record, show_traveller_name=show_traveller_name)
            for record in records
        ],
    )
