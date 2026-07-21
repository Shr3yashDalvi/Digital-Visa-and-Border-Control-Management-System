"""
Entry/exit history routes.
"""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.entry_exit import EntryExitHistoryResponse
from app.services.entry_exit_service import get_entry_exit_history

router = APIRouter()


@router.get("/history", response_model=EntryExitHistoryResponse)
def read_entry_exit_history(
    user_id: Optional[int] = Query(
        None,
        description="Optional traveller user id filter for admin/officer",
    ),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get entry/exit travel history.

    - Traveller: own history only
    - Admin / Officer: all travellers' records, or one traveller when user_id is set
    """
    return get_entry_exit_history(db, current_user, user_id=user_id)
