"""
Import all models so Alembic and SQLAlchemy can discover every table.

When you add a new model file, import it here.
"""

from app.core.database import Base
from app.models.document import Document
from app.models.entry_exit import EntryExitRecord
from app.models.notification import Notification
from app.models.user import User
from app.models.visa_application import VisaApplication
from app.models.visa_code import VisaCode

__all__ = [
    "Base",
    "User",
    "VisaApplication",
    "Document",
    "VisaCode",
    "EntryExitRecord",
    "Notification",
]
