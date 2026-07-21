"""
Notification routes — list and mark notifications as read.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.notification import (
    MarkNotificationReadResponse,
    NotificationListResponse,
    NotificationResponse,
)
from app.services.notification_service import (
    list_notifications,
    mark_notification_as_read,
)

router = APIRouter()


@router.get("", response_model=NotificationListResponse)
def read_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    List all notifications for the logged-in user.

    Includes unread count. May auto-create a visa expiry warning when due.
    """
    return list_notifications(db, current_user)


@router.patch("/{notification_id}/read", response_model=MarkNotificationReadResponse)
def mark_one_notification_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Mark a single notification as read."""
    notification = mark_notification_as_read(db, current_user, notification_id)
    return MarkNotificationReadResponse(
        message="Notification marked as read",
        notification=NotificationResponse.model_validate(notification),
    )
