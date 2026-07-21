"""
User model — stores login info and role for travellers, admins, and officers.
"""

import enum
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, String, TypeDecorator
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.entry_exit import EntryExitRecord
    from app.models.notification import Notification
    from app.models.visa_application import VisaApplication


class UserRole(str, enum.Enum):
    """The three roles in our system."""

    TRAVELLER = "traveller"
    ADMIN = "admin"
    OFFICER = "officer"


class UserRoleType(TypeDecorator):
    """
    Store role as string in DB, expose as UserRole in Python.

    Handles legacy values like 'ADMIN' and current lowercase values like 'admin'.
    """

    impl = String(20)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if isinstance(value, UserRole):
            return value.value
        if isinstance(value, str):
            return value.lower()
        return value

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        return UserRole(str(value).lower())


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        UserRoleType(),
        nullable=False,
        default=UserRole.TRAVELLER,
    )
    passport_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    nationality: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    # Relationships — link to other tables
    visa_applications: Mapped[list["VisaApplication"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
    entry_exit_records: Mapped[list["EntryExitRecord"]] = relationship(
        back_populates="user",
        foreign_keys="EntryExitRecord.user_id",
        cascade="all, delete-orphan",
    )
    notifications: Mapped[list["Notification"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
    officer_records: Mapped[list["EntryExitRecord"]] = relationship(
        back_populates="recorded_by_officer",
        foreign_keys="EntryExitRecord.recorded_by_officer_id",
    )
