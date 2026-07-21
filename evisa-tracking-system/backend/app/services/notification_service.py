"""
Notification service — create, list, and mark notifications as read.
"""

from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.notification import Notification
from app.models.visa_application import ApplicationStatus, VisaApplication
from app.models.user import User
from app.schemas.notification import NotificationListResponse, NotificationResponse

EXPIRY_WARNING_PREFIX = "Your visa is expiring soon"
EXPIRY_WARNING_DAYS = 30


def create_notification(db: Session, user_id: int, message: str) -> Notification:
    """Create a new notification for a user."""
    notification = Notification(
        user_id=user_id,
        message=message,
        is_read=False,
    )
    db.add(notification)
    return notification


def _maybe_create_expiry_warning(db: Session, user_id: int) -> None:
    """
    Create a one-time warning if the visa expires within 30 days.

    Called when the user fetches notifications so we don't need a cron job.
    """
    application = (
        db.query(VisaApplication)
        .filter(VisaApplication.user_id == user_id)
        .first()
    )
    if not application or not application.expiry_date:
        return

    if application.application_status not in {
        ApplicationStatus.APPROVED,
        ApplicationStatus.ACTIVE,
    }:
        return

    days_left = (application.expiry_date - date.today()).days
    if days_left < 0 or days_left > EXPIRY_WARNING_DAYS:
        return

    existing_warning = (
        db.query(Notification)
        .filter(
            Notification.user_id == user_id,
            Notification.message.like(f"{EXPIRY_WARNING_PREFIX}%"),
        )
        .first()
    )
    if existing_warning:
        return

    create_notification(
        db,
        user_id=user_id,
        message=(
            f"{EXPIRY_WARNING_PREFIX}. "
            f"{days_left} day(s) remaining until {application.expiry_date.isoformat()}."
        ),
    )
    db.commit()


def list_notifications(db: Session, user: User) -> NotificationListResponse:
    """Return all notifications for the logged-in user."""
    _maybe_create_expiry_warning(db, user.id)

    notifications = (
        db.query(Notification)
        .filter(Notification.user_id == user.id)
        .order_by(Notification.created_at.desc())
        .all()
    )

    unread_count = sum(1 for item in notifications if not item.is_read)

    return NotificationListResponse(
        total=len(notifications),
        unread_count=unread_count,
        notifications=[
            NotificationResponse.model_validate(item) for item in notifications
        ],
    )


def mark_notification_as_read(
    db: Session,
    user: User,
    notification_id: int,
) -> Notification:
    """Mark one notification as read. Users can only update their own."""
    notification = (
        db.query(Notification)
        .filter(
            Notification.id == notification_id,
            Notification.user_id == user.id,
        )
        .first()
    )

    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found",
        )

    notification.is_read = True
    db.commit()
    db.refresh(notification)
    return notification
