"""
EntryExitRecord model — stores airport entry and exit events.
"""

import enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.visa_code import VisaCode


class EntryExitType(str, enum.Enum):
    """Type of border crossing event."""

    ENTRY = "ENTRY"
    EXIT = "EXIT"


class EntryExitRecord(Base):
    __tablename__ = "entry_exit_records"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    visa_code_id: Mapped[int] = mapped_column(
        ForeignKey("visa_codes.id"),
        nullable=False,
        index=True,
    )
    type: Mapped[EntryExitType] = mapped_column(
        Enum(EntryExitType, name="entry_exit_type"),
        nullable=False,
    )
    country: Mapped[str] = mapped_column(String(100), nullable=False)
    airport: Mapped[str] = mapped_column(String(150), nullable=False)
    recorded_by_officer_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    # Relationships
    user: Mapped["User"] = relationship(
        back_populates="entry_exit_records",
        foreign_keys=[user_id],
    )
    visa_code: Mapped["VisaCode"] = relationship(back_populates="entry_exit_records")
    recorded_by_officer: Mapped["User"] = relationship(
        back_populates="officer_records",
        foreign_keys=[recorded_by_officer_id],
    )
