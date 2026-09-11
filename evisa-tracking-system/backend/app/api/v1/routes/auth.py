"""
Authentication routes: register, login, and current user profile.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token, get_current_user
from app.models.user import User
from app.schemas.auth import TokenResponse, UserLogin, UserRegister, UserResponse
from app.services.auth_service import authenticate_user, register_user

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=201)
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """
    Register a new traveller account.

    Public registration always creates role=traveller.
    Admin/officer accounts are not creatable via this endpoint.
    """
    user = register_user(db, user_data)
    return user


@router.post("/login", response_model=TokenResponse)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """
    Log in with email and password.

    Returns a JWT access token. Use it in Swagger:
    1. Copy access_token from the response
    2. Click Authorize (top right)
    3. Paste token and click Authorize
    """
    user = authenticate_user(db, credentials.email, credentials.password)

    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "email": user.email,
            "role": user.role.value,
        }
    )

    return TokenResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user),
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """
    Get the currently logged-in user's profile.

    Requires Authorization header: Bearer <token>
    """
    return current_user
