"""
Seed demo accounts for local testing and Render Shell.

Run from the backend folder:
    python -m scripts.seed_test_users

Or:
    python scripts/seed_test_users.py

Demo password for all accounts: test123

Traveller: traveller@test.com
Admin:     admin@test.com
Officer:   officer@test.com
"""

import sys
from pathlib import Path

# Ensure backend/ is on the path when run as a script
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User, UserRole

DEMO_USERS = [
    {
        "name": "Demo Traveller",
        "email": "traveller@test.com",
        "password": "test123",
        "role": UserRole.TRAVELLER,
        "passport_number": "P9999001",
        "nationality": "Indian",
        "label": "Traveller",
    },
    {
        "name": "Demo Admin",
        "email": "admin@test.com",
        "password": "test123",
        "role": UserRole.ADMIN,
        "passport_number": None,
        "nationality": None,
        "label": "Admin",
    },
    {
        "name": "Demo Officer",
        "email": "officer@test.com",
        "password": "test123",
        "role": UserRole.OFFICER,
        "passport_number": None,
        "nationality": None,
        "label": "Officer",
    },
]


def seed_test_users() -> None:
    """Create demo users if they do not already exist (safe to re-run)."""
    db = SessionLocal()
    try:
        for item in DEMO_USERS:
            existing = db.query(User).filter(User.email == item["email"]).first()
            if existing:
                print(f"{item['label']} already exists ({item['email']})")
                continue

            user = User(
                name=item["name"],
                email=item["email"],
                password_hash=hash_password(item["password"]),
                role=item["role"],
                passport_number=item["passport_number"],
                nationality=item["nationality"],
            )
            db.add(user)
            print(f"{item['label']} created ({item['email']})")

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
