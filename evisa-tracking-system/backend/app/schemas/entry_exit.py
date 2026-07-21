"""
Pydantic schemas for entry/exit history.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class EntryExitHistoryItem(BaseModel):
    """One entry or exit event in travel history."""

    id: int
    user_id: int
    traveller_name: Optional[str] = None
    visa_code_id: int
    visa_code: Optional[str] = None
    type: str
    country: str
    airport: str
    recorded_by_officer_id: int
    officer_name: Optional[str] = None
    recorded_at: datetime


class EntryExitHistoryResponse(BaseModel):
    """Travel history list with current stay status."""

    current_stay_status: str
    total_records: int
    records: list[EntryExitHistoryItem]
