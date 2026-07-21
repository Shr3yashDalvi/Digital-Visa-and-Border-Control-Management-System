"""
Schengen-style 90/180 day stay calculator.

Rule (simplified for learning):
- Maximum 90 days allowed inside the area
- Counted over a rolling 180-day window
- Uses entry/exit records to calculate days present
"""

from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.models.entry_exit import EntryExitRecord, EntryExitType

MAX_ALLOWED_DAYS = 90
ROLLING_PERIOD_DAYS = 180
WARNING_THRESHOLD = 75


def _build_stay_intervals(records: list[EntryExitRecord]) -> list[tuple[date, date]]:
    """
    Convert entry/exit records into stay intervals.

    Example:
        ENTRY Jan 1, EXIT Jan 10  -> (Jan 1, Jan 10)
        ENTRY Mar 1, no EXIT yet  -> (Mar 1, today)
    """
    intervals: list[tuple[date, date]] = []
    open_entry: date | None = None

    sorted_records = sorted(records, key=lambda record: record.recorded_at)

    for record in sorted_records:
        record_date = record.recorded_at.date()

        if record.type == EntryExitType.ENTRY:
            open_entry = record_date
        elif record.type == EntryExitType.EXIT and open_entry is not None:
            intervals.append((open_entry, record_date))
            open_entry = None

    if open_entry is not None:
        intervals.append((open_entry, date.today()))

    return intervals


def _count_days_in_window(
    intervals: list[tuple[date, date]],
    window_start: date,
    window_end: date,
) -> int:
    """Count calendar days spent inside across all intervals within the window."""
    total_days = 0

    for stay_start, stay_end in intervals:
        overlap_start = max(stay_start, window_start)
        overlap_end = min(stay_end, window_end)

        if overlap_start <= overlap_end:
            total_days += (overlap_end - overlap_start).days + 1

    return total_days


def _determine_status(days_used: int) -> str:
    """
    Return stay status label for dashboard/UI colors.

    - SAFE: comfortably within limit
    - WARNING: approaching 90-day limit
    - LIMIT_REACHED: 90 days or more used
    """
    if days_used >= MAX_ALLOWED_DAYS:
        return "LIMIT_REACHED"
    if days_used >= WARNING_THRESHOLD:
        return "WARNING"
    return "SAFE"


def _current_stay_status(records: list[EntryExitRecord]) -> str:
    """Return INSIDE if the latest record is ENTRY, otherwise OUTSIDE."""
    if not records:
        return "OUTSIDE"

    latest = max(records, key=lambda record: record.recorded_at)
    if latest.type == EntryExitType.ENTRY:
        return "INSIDE"
    return "OUTSIDE"


def calculate_stay_for_user(db: Session, user_id: int) -> dict:
    """
    Calculate 90/180 day stay usage for a traveller.

    Returns a dictionary used by API schemas.
    """
    records = (
        db.query(EntryExitRecord)
        .filter(EntryExitRecord.user_id == user_id)
        .order_by(EntryExitRecord.recorded_at.asc())
        .all()
    )

    today = date.today()
    window_start = today - timedelta(days=ROLLING_PERIOD_DAYS - 1)

    intervals = _build_stay_intervals(records)
    days_used = _count_days_in_window(intervals, window_start, today)
    days_remaining = max(MAX_ALLOWED_DAYS - days_used, 0)

    return {
        "rolling_period_days": ROLLING_PERIOD_DAYS,
        "max_allowed_days": MAX_ALLOWED_DAYS,
        "window_start": window_start,
        "window_end": today,
        "days_used_in_last_180": days_used,
        "days_remaining": days_remaining,
        "status": _determine_status(days_used),
        "current_stay_status": _current_stay_status(records),
        "calculation_date": today,
    }
