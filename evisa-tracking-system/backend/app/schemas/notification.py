"""
Pydantic schemas for notification API responses.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class NotificationResponse(BaseModel):
    """Single notification item."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    message: str
    is_read: bool
    created_at: datetime


class NotificationListResponse(BaseModel):
    """List of notifications for the logged-in user."""

    total: int
    unread_count: int
    notifications: list[NotificationResponse]


class MarkNotificationReadResponse(BaseModel):
    """Response after marking one notification as read."""

    message: str
    notification: NotificationResponse
