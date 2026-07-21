"""
Visa application routes for travellers.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_traveller
from app.models.user import User
from app.schemas.visa import (
    DaysLeftResponse,
    StayCalculatorResponse,
    TravellerDashboardResponse,
    VisaApplicationCreate,
    VisaApplicationResponse,
    VisaStatusResponse,
)
from app.services.visa_service import (
    apply_for_visa,
    get_days_left,
    get_my_application,
    get_stay_calculator,
    get_traveller_dashboard,
    get_visa_status,
)

router = APIRouter()


@router.post("/apply", response_model=VisaApplicationResponse, status_code=201)
def submit_visa_application(
    application_data: VisaApplicationCreate,
    current_user: User = Depends(require_traveller),
    db: Session = Depends(get_db),
):
    """
    Submit a new visa application.

    - Only travellers can apply
    - One application per traveller (initially)
    - Status starts as SUBMITTED
    """
    application = apply_for_visa(db, current_user, application_data)
    return application


@router.get("/my-application", response_model=VisaApplicationResponse)
def read_my_application(
    current_user: User = Depends(require_traveller),
    db: Session = Depends(get_db),
):
    """
    Get the logged-in traveller's visa application.

    Returns 404 if the traveller has not applied yet.
    """
    application = get_my_application(db, current_user)
    return application


@router.get("/dashboard", response_model=TravellerDashboardResponse)
def read_traveller_dashboard(
    current_user: User = Depends(require_traveller),
    db: Session = Depends(get_db),
):
    """
    Get the full traveller visa dashboard.

    Includes status, dates, days left, visa code, QR URL,
    documents, latest entry/exit, and recent notifications.
    """
    return get_traveller_dashboard(db, current_user)


@router.get("/status", response_model=VisaStatusResponse)
def read_visa_status(
    current_user: User = Depends(require_traveller),
    db: Session = Depends(get_db),
):
    """Get visa application status summary."""
    return get_visa_status(db, current_user)


@router.get("/days-left", response_model=DaysLeftResponse)
def read_days_left(
    current_user: User = Depends(require_traveller),
    db: Session = Depends(get_db),
):
    """Get remaining days on the visa."""
    return get_days_left(db, current_user)


@router.get("/stay-calculator", response_model=StayCalculatorResponse)
def read_stay_calculator(
    current_user: User = Depends(require_traveller),
    db: Session = Depends(get_db),
):
    """
    Calculate Schengen-style 90/180 day stay usage.

    Returns days used, days remaining, and SAFE / WARNING / LIMIT_REACHED status.
    """
    return get_stay_calculator(db, current_user)
