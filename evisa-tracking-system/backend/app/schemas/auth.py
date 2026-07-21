"""
Pydantic schemas for authentication requests and responses.

Schemas validate incoming JSON and shape outgoing JSON.
They are NOT database models — they define the API contract.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

from app.models.user import UserRole


class UserRegister(BaseModel):
    """Data required to register a new user."""

    name: str = Field(..., min_length=2, max_length=100, examples=["John Doe"])
    email: EmailStr = Field(..., examples=["john@example.com"])
    password: str = Field(..., min_length=6, max_length=72, examples=["secret123"])
    passport_number: Optional[str] = Field(None, max_length=50, examples=["P1234567"])
    nationality: Optional[str] = Field(None, max_length=100, examples=["Indian"])
    role: UserRole = Field(
        default=UserRole.TRAVELLER,
        description="Default is traveller. Use admin/officer only for testing.",
    )

    @model_validator(mode="after")
    def validate_traveller_identity_fields(self):
        """Travellers must provide passport number and nationality."""
        if self.role == UserRole.TRAVELLER:
            if not self.passport_number or not self.passport_number.strip():
                raise ValueError("Passport number is required for travellers.")
            if not self.nationality or not self.nationality.strip():
                raise ValueError("Nationality is required for travellers.")
        return self


class UserLogin(BaseModel):
    """Data required to log in."""

    email: EmailStr = Field(..., examples=["john@example.com"])
    password: str = Field(..., min_length=6, max_length=72, examples=["secret123"])


class UserResponse(BaseModel):
    """User data returned by the API (password is never included)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    role: UserRole
    passport_number: Optional[str] = None
    nationality: Optional[str] = None
    created_at: datetime


class TokenResponse(BaseModel):
    """Response after successful login."""

    access_token: str
    token_type: str = "bearer"
    user: UserResponse
