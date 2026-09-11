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
    """
    Public registration payload.

    Role is intentionally NOT accepted from clients.
    Backend always creates travellers.
    """

    name: str = Field(..., min_length=2, max_length=100, examples=["John Doe"])
    email: EmailStr = Field(..., examples=["john@example.com"])
    password: str = Field(..., min_length=6, max_length=72, examples=["secret123"])
    passport_number: str = Field(..., min_length=1, max_length=50, examples=["P1234567"])
    nationality: str = Field(..., min_length=1, max_length=100, examples=["Indian"])

    @model_validator(mode="after")
    def validate_traveller_identity_fields(self):
        """Passport number and nationality are always required for public registration."""
        if not self.passport_number or not self.passport_number.strip():
            raise ValueError("Passport number is required.")
        if not self.nationality or not self.nationality.strip():
            raise ValueError("Nationality is required.")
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
