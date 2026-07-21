"""
Admin dashboard routes — review applications and verify/reject documents.
"""

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_admin
from app.models.user import User
from app.schemas.admin import (
    AdminApplicationDetail,
    AdminApplicationListItem,
    ApplicationRejectRequest,
    DocumentRejectRequest,
    VisaActionRequest,
)
from app.schemas.document import DocumentResponse
from app.schemas.visa import VisaApplicationResponse
from app.schemas.visa_code import VisaCodeResponse
from app.services.admin_service import (
    approve_application,
    block_visa,
    force_stop_visa,
    generate_visa_code,
    get_all_applications,
    get_application_details,
    reject_application,
    reject_document,
    verify_document,
)

router = APIRouter()


@router.get("/only")
def admin_only_area(current_user: User = Depends(require_admin)):
    """Test route from Phase 5 — admin role check."""
    return {
        "message": "Welcome, admin!",
        "user_id": current_user.id,
        "role": current_user.role.value,
    }


@router.get("/applications", response_model=List[AdminApplicationListItem])
def list_applications(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Get all visa applications for the admin dashboard."""
    return get_all_applications(db)


@router.get("/applications/{application_id}", response_model=AdminApplicationDetail)
def get_application(
    application_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Get full application details including traveller info and documents."""
    return get_application_details(db, application_id)


@router.post("/documents/{document_id}/verify", response_model=DocumentResponse)
def verify_application_document(
    document_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Mark a document as VERIFIED."""
    document = verify_document(db, document_id)
    return document


@router.post("/documents/{document_id}/reject", response_model=DocumentResponse)
def reject_application_document(
    document_id: int,
    reject_data: DocumentRejectRequest,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Mark a document as REJECTED with a reason."""
    document = reject_document(db, document_id, reject_data.rejection_reason)
    return document


@router.post(
    "/applications/{application_id}/approve",
    response_model=VisaApplicationResponse,
)
def approve_visa_application(
    application_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """
    Approve a visa application.

    - All documents must be VERIFIED first
    - Sets issue_date to today and expiry_date based on travel dates
    - Sends notification to traveller
    """
    application = approve_application(db, application_id)
    return application


@router.post(
    "/applications/{application_id}/reject",
    response_model=VisaApplicationResponse,
)
def reject_visa_application(
    application_id: int,
    reject_data: ApplicationRejectRequest,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """
    Reject a visa application with a reason.

    Sends notification to traveller.
    """
    application = reject_application(db, application_id, reject_data.rejection_reason)
    return application


@router.post(
    "/applications/{application_id}/generate-code",
    response_model=VisaCodeResponse,
    status_code=201,
)
def generate_application_visa_code(
    application_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """
    Generate a unique 6-digit visa code and QR image.

    - Only for APPROVED applications
    - Saves QR PNG in uploads/qr_codes/
    - Sets application status to ACTIVE
    - Sends notification to traveller
    """
    visa_code = generate_visa_code(db, application_id)
    return visa_code


@router.post(
    "/applications/{application_id}/force-stop",
    response_model=VisaApplicationResponse,
)
def force_stop_visa_application(
    application_id: int,
    action_data: VisaActionRequest,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Force-stop an active visa and expire its code immediately."""
    application = force_stop_visa(db, application_id, action_data.reason)
    return application


@router.post(
    "/applications/{application_id}/block",
    response_model=VisaApplicationResponse,
)
def block_visa_application(
    application_id: int,
    action_data: VisaActionRequest,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Block an active visa and its code."""
    application = block_visa(db, application_id, action_data.reason)
    return application
