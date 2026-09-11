"""
Authentication business logic.

Routes should stay thin — they call functions from this service.
"""

from fastapi import HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.user import User, UserRole
from app.schemas.auth import UserRegister


def get_user_by_email(db: Session, email: str) -> User | None:
    """Find a user by email address."""
    return db.query(User).filter(User.email == email).first()


def _role_column_is_enum(db: Session) -> bool:
    """True when users.role is PostgreSQL enum user_role (Render / Alembic)."""
    row = db.execute(
        text(
            """
            SELECT udt_name
            FROM information_schema.columns
            WHERE table_schema = 'public'
              AND table_name = 'users'
              AND column_name = 'role'
            """
        )
    ).fetchone()
    return bool(row and row[0] == "user_role")


def register_user(db: Session, user_data: UserRegister) -> User:
    """
    Create a new traveller account with a hashed password.

    Security: role is ALWAYS traveller — even if a client tries to send
    admin/officer via Swagger/Postman (role is not in the public schema).
    """
    existing_user = get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    passport_number = user_data.passport_number.strip()
    nationality = user_data.nationality.strip()
    if not passport_number or not nationality:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passport number and nationality are required.",
        )

    hashed = hash_password(user_data.password)

    # On Render, role is enum user_role — CAST avoids VARCHAR mismatch.
    # Local VARCHAR setups insert the plain string.
    if _role_column_is_enum(db):
        result = db.execute(
            text(
                """
                INSERT INTO users (
                    name, email, password_hash, role,
                    passport_number, nationality, created_at
                )
                VALUES (
                    :name, :email, :password_hash, CAST(:role AS user_role),
                    :passport_number, :nationality, NOW()
                )
                RETURNING id
                """
            ),
            {
                "name": user_data.name,
                "email": str(user_data.email).lower(),
                "password_hash": hashed,
                "role": UserRole.TRAVELLER.value,
                "passport_number": passport_number,
                "nationality": nationality,
            },
        )
        user_id = result.scalar_one()
        db.commit()
        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="User was created but could not be loaded.",
            )
        return user

    new_user = User(
        name=user_data.name,
        email=str(user_data.email).lower(),
        password_hash=hashed,
        role=UserRole.TRAVELLER,
        passport_number=passport_number,
        nationality=nationality,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def authenticate_user(db: Session, email: str, password: str) -> User:
    """
    Verify email + password and return the user.

    Raises 401 if credentials are wrong.
    """
    user = get_user_by_email(db, email)
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user
