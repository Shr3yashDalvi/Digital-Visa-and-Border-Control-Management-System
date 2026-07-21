"""
VisaCode model — stores the 6-digit code and QR code for an approved visa.
"""

import enum
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.entry_exit import EntryExitRecord
    from app.models.visa_application import VisaApplication


class VisaCodeStatus(str, enum.Enum):
    """Status of a generated visa code."""

    ACTIVE = "ACTIVE"
    EXPIRED = "EXPIRED"
    BLOCKED = "BLOCKED"


class VisaCode(Base):
    __tablename__ = "visa_codes"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    application_id: Mapped[int] = mapped_column(
        ForeignKey("visa_applications.id"),
        nullable=False,
        unique=True,
        index=True,
    )
    code: Mapped[str] = mapped_column(String(6), unique=True, nullable=False, index=True)
    qr_code_url: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[VisaCodeStatus] = mapped_column(
        Enum(VisaCodeStatus, name="visa_code_status"),
        nullable=False,
        default=VisaCodeStatus.ACTIVE,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationships
    application: Mapped["VisaApplication"] = relationship(back_populates="visa_code")
    entry_exit_records: Mapped[list["EntryExitRecord"]] = relationship(
        back_populates="visa_code",
        cascade="all, delete-orphan",
    )
