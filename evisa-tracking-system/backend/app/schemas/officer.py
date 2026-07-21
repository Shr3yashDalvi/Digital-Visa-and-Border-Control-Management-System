"""
Pydantic schemas for airport officer verification.
"""

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.visa_application import ApplicationStatus
from app.models.visa_code import VisaCodeStatus


class OfficerTravellerSummary(BaseModel):
    """Traveller identity returned with officer verification."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    passport_number: Optional[str] = None
    nationality: Optional[str] = None


class OfficerVerificationResponse(BaseModel):
    """Result when an officer verifies a 6-digit visa code."""

    entry_allowed: str
    reason: Optional[str] = None
    code: str
    code_status: VisaCodeStatus
    traveller_id: int
    traveller: OfficerTravellerSummary
    traveller_name: str
    traveller_email: str
    passport_number: Optional[str] = None
    nationality: Optional[str] = None
    country: str
    visa_type: str
    visa_status: ApplicationStatus
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None
    is_expired: bool = False


class RecordEntryExitRequest(BaseModel):
    """Data required when officer records entry or exit."""

    code: str = Field(..., min_length=6, max_length=6, examples=["482917"])
    country: str = Field(..., min_length=2, max_length=100, examples=["Germany"])
    airport: str = Field(..., min_length=2, max_length=150, examples=["Frankfurt Airport"])


class EntryExitRecordResponse(BaseModel):
    """Entry or exit record returned after officer action."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    visa_code_id: int
    type: str
    country: str
    airport: str
    recorded_by_officer_id: int
    recorded_at: datetime
    current_stay_status: str
