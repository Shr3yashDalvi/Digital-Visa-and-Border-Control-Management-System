"""
Admin dashboard business logic — review applications and documents.
"""

from datetime import date, datetime, timedelta
from pathlib import Path

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.core.config import get_settings
from app.models.document import Document, DocumentStatus
from app.models.visa_application import ApplicationStatus, VisaApplication
from app.models.visa_code import VisaCode, VisaCodeStatus
from app.schemas.admin import (
    AdminApplicationDetail,
    AdminApplicationListItem,
    TravellerSummary,
)
from app.schemas.document import DocumentResponse
from app.schemas.visa_code import VisaCodeResponse
from app.services.notification_service import create_notification
from app.services.qr_service import generate_qr_code_image
from app.utils.code_generator import generate_unique_six_digit_code

settings = get_settings()


def _mark_application_under_review(application: VisaApplication) -> None:
    """Move application into review when admin starts checking documents."""
    if application.application_status in {
        ApplicationStatus.SUBMITTED,
        ApplicationStatus.DOCUMENTS_PENDING,
    }:
        application.application_status = ApplicationStatus.UNDER_REVIEW


def get_all_applications(db: Session) -> list[AdminApplicationListItem]:
    """Return all visa applications for the admin dashboard."""
    applications = (
        db.query(VisaApplication)
        .options(joinedload(VisaApplication.user), joinedload(VisaApplication.documents))
        .order_by(VisaApplication.created_at.desc())
        .all()
    )

    return [
        AdminApplicationListItem(
            id=application.id,
            user_id=application.user_id,
            traveller_name=application.user.name,
            traveller_email=application.user.email,
            country=application.country,
            visa_type=application.visa_type,
            application_status=application.application_status,
            documents_count=len(application.documents),
            created_at=application.created_at,
        )
        for application in applications
    ]


def get_application_details(db: Session, application_id: int) -> AdminApplicationDetail:
    """Return one application with traveller info, documents, and visa code."""
    application = (
        db.query(VisaApplication)
        .options(
            joinedload(VisaApplication.user),
            joinedload(VisaApplication.documents),
            joinedload(VisaApplication.visa_code),
        )
        .filter(VisaApplication.id == application_id)
        .first()
    )

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )

    visa_code_data = None
    if application.visa_code:
        visa_code_data = VisaCodeResponse.model_validate(application.visa_code)

    return AdminApplicationDetail(
        id=application.id,
        user_id=application.user_id,
        country=application.country,
        visa_type=application.visa_type,
        travel_purpose=application.travel_purpose,
        travel_start_date=application.travel_start_date,
        travel_end_date=application.travel_end_date,
        application_status=application.application_status,
        issue_date=application.issue_date,
        expiry_date=application.expiry_date,
        created_at=application.created_at,
        traveller=TravellerSummary.model_validate(application.user),
        documents=[DocumentResponse.model_validate(doc) for doc in application.documents],
        visa_code=visa_code_data,
    )


def _get_document_or_404(db: Session, document_id: int) -> Document:
    """Load a document with its parent application."""
    document = (
        db.query(Document)
        .options(joinedload(Document.application))
        .filter(Document.id == document_id)
        .first()
    )
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )
    return document


def verify_document(db: Session, document_id: int) -> Document:
    """Mark a document as VERIFIED."""
    document = _get_document_or_404(db, document_id)

    document.status = DocumentStatus.VERIFIED
    document.rejection_reason = None
    _mark_application_under_review(document.application)

    create_notification(
        db,
        user_id=document.application.user_id,
        message=(
            f"Your {document.document_type.replace('_', ' ')} document "
            "has been verified by admin."
        ),
    )

    db.commit()
    db.refresh(document)
    return document


def reject_document(db: Session, document_id: int, rejection_reason: str) -> Document:
    """Mark a document as REJECTED with a reason."""
    document = _get_document_or_404(db, document_id)

    document.status = DocumentStatus.REJECTED
    document.rejection_reason = rejection_reason
    _mark_application_under_review(document.application)

    create_notification(
        db,
        user_id=document.application.user_id,
        message=(
            f"Your {document.document_type.replace('_', ' ')} document was rejected. "
            f"Reason: {rejection_reason}"
        ),
    )

    db.commit()
    db.refresh(document)
    return document


def _get_application_or_404(db: Session, application_id: int) -> VisaApplication:
    """Load an application with documents and traveller."""
    application = (
        db.query(VisaApplication)
        .options(joinedload(VisaApplication.user), joinedload(VisaApplication.documents))
        .filter(VisaApplication.id == application_id)
        .first()
    )
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )
    return application


def _ensure_application_can_be_reviewed(application: VisaApplication) -> None:
    """Block approve/reject if application is already finalized."""
    if application.application_status in {
        ApplicationStatus.APPROVED,
        ApplicationStatus.ACTIVE,
        ApplicationStatus.REJECTED,
        ApplicationStatus.EXPIRED,
        ApplicationStatus.BLOCKED,
    }:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Application is already {application.application_status.value}",
        )


def _ensure_all_documents_verified(application: VisaApplication) -> None:
    """Require all uploaded documents to be verified before approval."""
    if not application.documents:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot approve application without uploaded documents",
        )

    unverified = [
        doc.document_type
        for doc in application.documents
        if doc.status != DocumentStatus.VERIFIED
    ]
    if unverified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"All documents must be verified before approval. Pending: {unverified}",
        )


def _calculate_expiry_date(application: VisaApplication, issue_date: date) -> date:
    """
    Set visa expiry date on approval.

    Uses travel end date if it is after issue date,
    otherwise defaults to 90 days from issue date.
    """
    if application.travel_end_date > issue_date:
        return application.travel_end_date
    return issue_date + timedelta(days=90)


def approve_application(db: Session, application_id: int) -> VisaApplication:
    """
    Approve a visa application.

    - Sets status to APPROVED
    - Sets issue_date and expiry_date
    - Creates a notification for the traveller
    """
    application = _get_application_or_404(db, application_id)
    _ensure_application_can_be_reviewed(application)
    _ensure_all_documents_verified(application)

    issue_date = date.today()
    expiry_date = _calculate_expiry_date(application, issue_date)

    application.application_status = ApplicationStatus.APPROVED
    application.issue_date = issue_date
    application.expiry_date = expiry_date

    create_notification(
        db,
        user_id=application.user_id,
        message=(
            f"Your visa application for {application.country} has been approved. "
            f"Valid until {expiry_date.isoformat()}."
        ),
    )

    db.commit()
    db.refresh(application)
    return application


def reject_application(
    db: Session,
    application_id: int,
    rejection_reason: str,
) -> VisaApplication:
    """
    Reject a visa application.

    - Sets status to REJECTED
    - Creates a notification with the reason
    """
    application = _get_application_or_404(db, application_id)
    _ensure_application_can_be_reviewed(application)

    application.application_status = ApplicationStatus.REJECTED

    create_notification(
        db,
        user_id=application.user_id,
        message=(
            f"Your visa application for {application.country} was rejected. "
            f"Reason: {rejection_reason}"
        ),
    )

    db.commit()
    db.refresh(application)
    return application


def _get_application_with_visa_code(db: Session, application_id: int) -> VisaApplication:
    """Load an application with visa code and traveller."""
    application = (
        db.query(VisaApplication)
        .options(
            joinedload(VisaApplication.user),
            joinedload(VisaApplication.visa_code),
        )
        .filter(VisaApplication.id == application_id)
        .first()
    )
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )
    return application


def _ensure_active_visa(application: VisaApplication) -> None:
    """Only ACTIVE applications can be force-stopped or blocked."""
    if application.application_status != ApplicationStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only active visas can be modified with this action",
        )


def force_stop_visa(db: Session, application_id: int, reason: str) -> VisaApplication:
    """
    Force-stop an active visa.

    - Sets application status to EXPIRED
    - Sets visa code status to EXPIRED with immediate expiry
    - Notifies traveller
    """
    application = _get_application_with_visa_code(db, application_id)
    _ensure_active_visa(application)

    application.application_status = ApplicationStatus.EXPIRED

    if application.visa_code:
        application.visa_code.status = VisaCodeStatus.EXPIRED
        application.visa_code.expires_at = datetime.utcnow()

    create_notification(
        db,
        user_id=application.user_id,
        message=(
            f"Your active visa has been force-stopped by admin. Reason: {reason}"
        ),
    )

    db.commit()
    db.refresh(application)
    return application


def block_visa(db: Session, application_id: int, reason: str) -> VisaApplication:
    """
    Block an active visa.

    - Sets application status to BLOCKED
    - Sets visa code status to BLOCKED
    - Notifies traveller
    """
    application = _get_application_with_visa_code(db, application_id)
    _ensure_active_visa(application)

    application.application_status = ApplicationStatus.BLOCKED

    if application.visa_code:
        application.visa_code.status = VisaCodeStatus.BLOCKED

    create_notification(
        db,
        user_id=application.user_id,
        message=f"Your visa has been blocked by admin. Reason: {reason}",
    )

    db.commit()
    db.refresh(application)
    return application


def generate_visa_code(db: Session, application_id: int) -> VisaCode:
    """
    Generate a unique 6-digit visa code and QR image for an approved application.

    - Only APPROVED applications are allowed
    - Creates visa_codes record
    - Sets application status to ACTIVE
    - Creates notification for traveller
    """
    application = (
        db.query(VisaApplication)
        .options(joinedload(VisaApplication.visa_code))
        .filter(VisaApplication.id == application_id)
        .first()
    )
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )

    if application.application_status != ApplicationStatus.APPROVED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only approved applications can generate a visa code",
        )

    if application.visa_code:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Visa code already generated for this application",
        )

    code = generate_unique_six_digit_code(db)

    # QR contains the 6-digit code (officer uses it at verification)
    qr_file_path = Path(settings.UPLOAD_DIR) / "qr_codes" / f"{code}.png"
    qr_code_url = generate_qr_code_image(code, qr_file_path)

    expires_at = None
    if application.expiry_date:
        expires_at = datetime.combine(application.expiry_date, datetime.max.time())

    visa_code = VisaCode(
        application_id=application.id,
        code=code,
        qr_code_url=qr_code_url,
        status=VisaCodeStatus.ACTIVE,
        expires_at=expires_at,
    )

    application.application_status = ApplicationStatus.ACTIVE

    create_notification(
        db,
        user_id=application.user_id,
        message=(
            f"Your visa code has been generated: {code}. "
            "Present this code or QR at the airport."
        ),
    )

    db.add(visa_code)
    db.commit()
    db.refresh(visa_code)
    return visa_code
