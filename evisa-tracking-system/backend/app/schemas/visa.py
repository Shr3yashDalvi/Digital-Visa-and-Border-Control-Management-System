"""
Pydantic schemas for visa application requests and responses.
"""

from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.visa_application import ApplicationStatus
from app.schemas.document import DocumentResponse


class VisaApplicationCreate(BaseModel):
    """Data required when a traveller applies for a visa."""

    country: str = Field(..., min_length=2, max_length=100, examples=["Germany"])
    visa_type: str = Field(..., min_length=2, max_length=50, examples=["Schengen Tourist"])
    travel_purpose: str = Field(
        ...,
        min_length=5,
        max_length=1000,
        examples=["Tourism and sightseeing"],
    )
    travel_start_date: date = Field(..., examples=["2026-08-01"])
    travel_end_date: date = Field(..., examples=["2026-08-20"])

    @model_validator(mode="after")
    def validate_travel_dates(self):
        """End date must be on or after start date."""
        if self.travel_end_date < self.travel_start_date:
            raise ValueError("travel_end_date must be on or after travel_start_date")
        return self


class VisaApplicationResponse(BaseModel):
    """Visa application data returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    country: str
    visa_type: str
    travel_purpose: str
    travel_start_date: date
    travel_end_date: date
    application_status: ApplicationStatus
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None
    created_at: datetime


class NotificationSummary(BaseModel):
    """Short notification item for traveller dashboard."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    message: str
    is_read: bool
    created_at: datetime


class LatestEntryExitSummary(BaseModel):
    """Most recent border crossing record for the traveller."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    type: str
    country: str
    airport: str
    recorded_at: datetime


class StayCalculatorSummary(BaseModel):
    """Compact stay calculator block for traveller dashboard."""

    days_used_in_last_180: int
    days_remaining: int
    status: str
    current_stay_status: str


class TravellerDashboardResponse(BaseModel):
    """Full visa dashboard data for a traveller."""

    application_id: int
    visa_status: ApplicationStatus
    country: str
    visa_type: str
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None
    days_left: Optional[int] = None
    visa_code: Optional[str] = None
    qr_code_url: Optional[str] = None
    documents: List[DocumentResponse] = []
    latest_entry_exit: Optional[LatestEntryExitSummary] = None
    notifications: List[NotificationSummary] = []
    stay_calculator: Optional[StayCalculatorSummary] = None


class VisaStatusResponse(BaseModel):
    """Visa status summary."""

    application_id: int
    visa_status: ApplicationStatus
    country: str
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None


class DaysLeftResponse(BaseModel):
    """Visa days remaining summary."""

    application_id: int
    visa_status: ApplicationStatus
    expiry_date: Optional[date] = None
    days_left: Optional[int] = None
    is_expired: bool = False


class StayCalculatorResponse(BaseModel):
    """90/180 day Schengen-style stay calculator result."""

    rolling_period_days: int = 180
    max_allowed_days: int = 90
    window_start: date
    window_end: date
    days_used_in_last_180: int
    days_remaining: int
    status: str
    current_stay_status: str
    calculation_date: date

