"""
Pydantic schemas for visa code responses.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.visa_code import VisaCodeStatus


class VisaCodeResponse(BaseModel):
    """Visa code and QR path returned after generation."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int
    code: str
    qr_code_url: str
    status: VisaCodeStatus
    created_at: datetime
    expires_at: Optional[datetime] = None
