"""
Visa application business logic.
"""

from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.models.entry_exit import EntryExitRecord
from app.models.notification import Notification
from app.models.user import User
from app.models.visa_application import ApplicationStatus, VisaApplication
from app.schemas.document import DocumentResponse
from app.schemas.visa import (
    DaysLeftResponse,
    StayCalculatorResponse,
    StayCalculatorSummary,
    TravellerDashboardResponse,
    VisaApplicationCreate,
    VisaStatusResponse,
)
from app.services.stay_calculator import calculate_stay_for_user
from app.services.notification_service import create_notification


def get_user_application(db: Session, user_id: int) -> VisaApplication | None:
    """Return the traveller's visa application if one exists."""
    return (
        db.query(VisaApplication)
        .filter(VisaApplication.user_id == user_id)
        .first()
    )


def get_user_application_with_details(db: Session, user_id: int) -> VisaApplication | None:
    """Return application with documents and visa code loaded."""
    return (
        db.query(VisaApplication)
        .options(
            joinedload(VisaApplication.documents),
            joinedload(VisaApplication.visa_code),
        )
        .filter(VisaApplication.user_id == user_id)
        .first()
    )


def calculate_days_left(expiry_date: date | None) -> int | None:
    """Calculate days remaining until visa expiry."""
    if not expiry_date:
        return None
    return (expiry_date - date.today()).days


def apply_for_visa(
    db: Session,
    user: User,
    application_data: VisaApplicationCreate,
) -> VisaApplication:
    """
    Create a new visa application for the logged-in traveller.

    Business rule: one application per traveller (for now).
    Status starts as SUBMITTED.
    """
    existing_application = get_user_application(db, user.id)
    if existing_application:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You already have a visa application. Only one application is allowed.",
        )

    new_application = VisaApplication(
        user_id=user.id,
        country=application_data.country,
        visa_type=application_data.visa_type,
        travel_purpose=application_data.travel_purpose,
        travel_start_date=application_data.travel_start_date,
        travel_end_date=application_data.travel_end_date,
        application_status=ApplicationStatus.SUBMITTED,
    )

    db.add(new_application)

    create_notification(
        db,
        user_id=user.id,
        message=(
            f"Your visa application for {application_data.country} "
            "has been submitted successfully."
        ),
    )

    db.commit()
    db.refresh(new_application)
    return new_application


def get_my_application(db: Session, user: User) -> VisaApplication:
    """Return the traveller's application or raise 404 if not found."""
    application = get_user_application(db, user.id)
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No visa application found. Please apply first.",
        )
    return application


def get_visa_status(db: Session, user: User) -> VisaStatusResponse:
    """Return visa status summary for the traveller."""
    application = get_my_application(db, user)
    return VisaStatusResponse(
        application_id=application.id,
        visa_status=application.application_status,
        country=application.country,
        issue_date=application.issue_date,
        expiry_date=application.expiry_date,
    )


def get_days_left(db: Session, user: User) -> DaysLeftResponse:
    """Return how many days remain on the traveller's visa."""
    application = get_my_application(db, user)
    days_left = calculate_days_left(application.expiry_date)

    return DaysLeftResponse(
        application_id=application.id,
        visa_status=application.application_status,
        expiry_date=application.expiry_date,
        days_left=days_left,
        is_expired=days_left is not None and days_left < 0,
    )


def get_traveller_dashboard(db: Session, user: User) -> TravellerDashboardResponse:
    """Build the full traveller visa dashboard."""
    application = get_user_application_with_details(db, user.id)
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No visa application found. Please apply first.",
        )

    latest_entry_exit = (
        db.query(EntryExitRecord)
        .filter(EntryExitRecord.user_id == user.id)
        .order_by(EntryExitRecord.recorded_at.desc())
        .first()
    )

    notifications = (
        db.query(Notification)
        .filter(Notification.user_id == user.id)
        .order_by(Notification.created_at.desc())
        .limit(10)
        .all()
    )

    days_left = calculate_days_left(application.expiry_date)
    visa_code = application.visa_code.code if application.visa_code else None
    qr_code_url = application.visa_code.qr_code_url if application.visa_code else None
    stay_data = calculate_stay_for_user(db, user.id)

    return TravellerDashboardResponse(
        application_id=application.id,
        visa_status=application.application_status,
        country=application.country,
        visa_type=application.visa_type,
        issue_date=application.issue_date,
        expiry_date=application.expiry_date,
        days_left=days_left,
        visa_code=visa_code,
        qr_code_url=qr_code_url,
        documents=[DocumentResponse.model_validate(doc) for doc in application.documents],
        latest_entry_exit=latest_entry_exit,
        notifications=notifications,
        stay_calculator=StayCalculatorSummary(
            days_used_in_last_180=stay_data["days_used_in_last_180"],
            days_remaining=stay_data["days_remaining"],
            status=stay_data["status"],
            current_stay_status=stay_data["current_stay_status"],
        ),
    )


def get_stay_calculator(db: Session, user: User) -> StayCalculatorResponse:
    """Return detailed 90/180 day stay calculator data for traveller."""
    get_my_application(db, user)
    stay_data = calculate_stay_for_user(db, user.id)
    return StayCalculatorResponse(**stay_data)
