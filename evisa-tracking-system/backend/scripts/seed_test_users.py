"""
Seed private internal staff accounts + optional traveller demo.

Run from the backend folder:
    python -m scripts.seed_test_users

Creates/updates:
- Traveller demo (optional)
- Private Admin
- Private Border Officer

Also disables old public demo admin/officer emails so they can no longer log in.
"""

import secrets
import sys
from pathlib import Path

# Ensure backend/ is on the path when run as a script
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import text

from app.core.database import SessionLocal
from app.core.security import hash_password

# Active accounts to create/update
SEED_USERS = [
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
        "name": "Portal Admin",
        "email": "shreyash@gmail.com",
        "password": "188224",
        "role": "admin",
        "passport_number": None,
        "nationality": None,
        "label": "Admin",
    },
    {
        "name": "Border Officer",
        "email": "dalvi@gmail.com",
        "password": "188224",
        "role": "officer",
        "passport_number": None,
        "nationality": None,
        "label": "Officer",
    },
]

# Old public demo staff accounts — demote + randomize password so they fail login
OLD_PUBLIC_DEMO_STAFF = [
    "admin@test.com",
    "officer@test.com",
]


def _role_is_enum(db) -> bool:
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


def _upsert_sql(use_enum_cast: bool):
    role_expr = "CAST(:role AS user_role)" if use_enum_cast else ":role"
    return text(
        f"""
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
            {role_expr},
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


def _disable_old_sql(use_enum_cast: bool):
    role_expr = "CAST('traveller' AS user_role)" if use_enum_cast else "'traveller'"
    return text(
        f"""
        UPDATE users
        SET
            password_hash = :password_hash,
            role = {role_expr}
        WHERE email = :email
        """
    )


def seed_test_users() -> None:
    """Create/update private staff + optional traveller; disable old demo staff."""
    db = SessionLocal()
    try:
        use_enum_cast = _role_is_enum(db)
        upsert_sql = _upsert_sql(use_enum_cast)
        disable_sql = _disable_old_sql(use_enum_cast)

        for item in SEED_USERS:
            hashed_password = hash_password(item["password"])
            db.execute(
                upsert_sql,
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

        for email in OLD_PUBLIC_DEMO_STAFF:
            # Random unknown password — old demo logins will fail
            unknown_hash = hash_password(secrets.token_urlsafe(32))
            result = db.execute(
                disable_sql,
                {"email": email, "password_hash": unknown_hash},
            )
            if result.rowcount:
                print(f"Disabled old public demo account: {email}")
            else:
                print(f"Old demo account not found (ok): {email}")

        db.commit()
        print("Seeding complete.")
        print("Old public admin/officer demo accounts are disabled.")
    except Exception as exc:
        db.rollback()
        print(f"Seeding failed: {exc}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_test_users()
