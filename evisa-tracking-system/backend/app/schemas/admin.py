"""
Pydantic schemas for admin dashboard APIs.
"""

from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.visa_application import ApplicationStatus
from app.schemas.document import DocumentResponse
from app.schemas.visa_code import VisaCodeResponse


class TravellerSummary(BaseModel):
    """Basic traveller info shown to admin."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    passport_number: Optional[str] = None
    nationality: Optional[str] = None


class AdminApplicationListItem(BaseModel):
    """Application row in admin applications list."""

    id: int
    user_id: int
    traveller_name: str
    traveller_email: str
    country: str
    visa_type: str
    application_status: ApplicationStatus
    documents_count: int
    created_at: datetime


class AdminApplicationDetail(BaseModel):
    """Full application details for admin review."""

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
    traveller: TravellerSummary
    documents: List[DocumentResponse]
    visa_code: Optional[VisaCodeResponse] = None


class VisaActionRequest(BaseModel):
    """Reason when admin force-stops or blocks an active visa."""

    reason: str = Field(
        ...,
        min_length=3,
        max_length=1000,
        examples=["Security review required."],
    )


class DocumentRejectRequest(BaseModel):
    """Reason when admin rejects a document."""

    rejection_reason: str = Field(
        ...,
        min_length=3,
        max_length=1000,
        examples=["Passport image is blurry. Please upload a clearer scan."],
    )


class ApplicationRejectRequest(BaseModel):
    """Reason when admin rejects a visa application."""

    rejection_reason: str = Field(
        ...,
        min_length=3,
        max_length=1000,
        examples=["Application does not meet visa requirements."],
    )
