"""
Seed demo accounts for local testing.

Run from backend folder with venv activated:
    python scripts/seed_demo_users.py

Demo password for all accounts: test123
"""

import sys
from pathlib import Path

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
    },
    {
        "name": "Demo Admin",
        "email": "admin@test.com",
        "password": "test123",
        "role": UserRole.ADMIN,
        "passport_number": None,
        "nationality": None,
    },
    {
        "name": "Demo Officer",
        "email": "officer@test.com",
        "password": "test123",
        "role": UserRole.OFFICER,
        "passport_number": None,
        "nationality": None,
    },
]


def seed_demo_users() -> None:
    db = SessionLocal()
    try:
        for item in DEMO_USERS:
            existing = db.query(User).filter(User.email == item["email"]).first()
            if existing:
                print(f"Skip (exists): {item['email']}")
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
            print(f"Created: {item['email']} ({item['role'].value})")

        db.commit()
        print("Demo user seeding complete.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_users()
