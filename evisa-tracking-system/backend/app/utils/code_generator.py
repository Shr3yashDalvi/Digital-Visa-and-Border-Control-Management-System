"""
Generate unique 6-digit visa codes.
"""

import random

from sqlalchemy.orm import Session

from app.models.visa_code import VisaCode


def generate_unique_six_digit_code(db: Session, max_attempts: int = 100) -> str:
    """
    Generate a unique 6-digit code (000000–999999).

    Checks the database to avoid duplicates.
    """
    for _ in range(max_attempts):
        code = f"{random.randint(0, 999999):06d}"
        exists = db.query(VisaCode.id).filter(VisaCode.code == code).first()
        if not exists:
            return code

    raise RuntimeError("Unable to generate a unique 6-digit visa code")
