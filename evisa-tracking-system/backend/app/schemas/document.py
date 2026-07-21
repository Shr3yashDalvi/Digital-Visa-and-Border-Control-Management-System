"""
Pydantic schemas for document upload responses.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.document import DocumentStatus


class DocumentResponse(BaseModel):
    """Document record returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int
    document_type: str
    file_url: str
    status: DocumentStatus
    rejection_reason: Optional[str] = None
    uploaded_at: datetime
