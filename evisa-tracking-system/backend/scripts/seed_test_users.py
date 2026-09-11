"""
Seed demo accounts for Render Shell (and local Alembic DBs with user_role enum).

Run from the backend folder:
    python -m scripts.seed_test_users

Demo password for all accounts: test123

Traveller: traveller@test.com / traveller
Admin:     admin@test.com / admin
Officer:   officer@test.com / officer
"""

import sys
from pathlib import Path

# Ensure backend/ is on the path when run as a script
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import text

from app.core.database import SessionLocal
from app.core.security import hash_password

DEMO_USERS = [
    {
        "name": "Demo Traveller",
        "email": "traveller@test.com",
        "password": "test123",
        "role": "traveller",
        "passport_number": "P9999001",
        "nationality": "Indian",
        "label": "Traveller",
    },
    {
        "name": "Demo Admin",
        "email": "admin@test.com",
        "password": "test123",
        "role": "admin",
        "passport_number": None,
        "nationality": None,
        "label": "Admin",
    },
    {
        "name": "Demo Officer",
        "email": "officer@test.com",
        "password": "test123",
        "role": "officer",
        "passport_number": None,
        "nationality": None,
        "label": "Officer",
    },
]

# Explicit CAST to PostgreSQL enum user_role (fixes VARCHAR mismatch on Render).
# ON CONFLICT (email) updates existing users — no duplicates.
UPSERT_SQL = text(
    """
    INSERT INTO users (
        name,
        email,
        password_hash,
        role,
        passport_number,
        nationality,
        created_at
    )
    VALUES (
        :name,
        :email,
        :password_hash,
        CAST(:role AS user_role),
        :passport_number,
        :nationality,
        NOW()
    )
    ON CONFLICT (email) DO UPDATE SET
        name = EXCLUDED.name,
        password_hash = EXCLUDED.password_hash,
        role = EXCLUDED.role,
        passport_number = EXCLUDED.passport_number,
        nationality = EXCLUDED.nationality
    """
)


def seed_test_users() -> None:
    """Create or update demo users (safe to re-run)."""
    db = SessionLocal()
    try:
        for item in DEMO_USERS:
            hashed_password = hash_password(item["password"])
            db.execute(
                UPSERT_SQL,
                {
                    "name": item["name"],
                    "email": item["email"],
                    "password_hash": hashed_password,
                    "role": item["role"],
                    "passport_number": item["passport_number"],
                    "nationality": item["nationality"],
                },
            )
            print(f"{item['label']} seeded")

        db.commit()
        print("Demo user seeding complete.")
        print("Password for all demo accounts: test123")
    except Exception as exc:
        db.rollback()
        print(f"Seeding failed: {exc}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_test_users()
