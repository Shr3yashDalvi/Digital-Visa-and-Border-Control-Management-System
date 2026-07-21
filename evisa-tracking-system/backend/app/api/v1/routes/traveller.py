"""
Traveller-only routes.

Full traveller features (visa apply, documents, etc.) are added in Phase 6+.
This route exists to test role-based access control.
"""

from fastapi import APIRouter, Depends

from app.core.security import require_traveller
from app.models.user import User

router = APIRouter()


@router.get("/only")
def traveller_only_area(current_user: User = Depends(require_traveller)):
    """
    Test route — only users with role=traveller can access.

    Returns 403 Forbidden for admin or officer.
    """
    return {
        "message": "Welcome, traveller!",
        "user_id": current_user.id,
        "role": current_user.role.value,
    }
