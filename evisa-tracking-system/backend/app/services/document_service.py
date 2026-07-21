"""
Document upload business logic — save files locally and store paths in DB.
"""

import os
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.document import Document, DocumentStatus, DocumentType
from app.models.user import User
from app.services.visa_service import get_my_application
from app.services.notification_service import create_notification

settings = get_settings()

# Allowed file extensions for uploads
ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}
ALLOWED_DOCUMENT_TYPES = {doc_type.value for doc_type in DocumentType}


def _get_upload_root() -> Path:
    """Return uploads folder path and create it if missing."""
    upload_root = Path(settings.UPLOAD_DIR)
    upload_root.mkdir(parents=True, exist_ok=True)
    return upload_root


def _validate_file(file: UploadFile) -> str:
    """
    Validate uploaded file extension and return the extension.

    Raises 400 if file type is not allowed.
    """
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File name is required",
        )

    extension = Path(file.filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed: {sorted(ALLOWED_EXTENSIONS)}",
        )
    return extension


def _validate_document_type(document_type: str) -> str:
    """Validate document type string against allowed values."""
    normalized = document_type.lower().strip()
    if normalized not in ALLOWED_DOCUMENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid document_type. Allowed: {sorted(ALLOWED_DOCUMENT_TYPES)}",
        )
    return normalized


async def save_upload_file(file: UploadFile, destination: Path) -> None:
    """Save uploaded file to disk with a size limit."""
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    contents = await file.read()

    if len(contents) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Max size is {settings.MAX_UPLOAD_SIZE_MB} MB",
        )

    destination.parent.mkdir(parents=True, exist_ok=True)
    with open(destination, "wb") as saved_file:
        saved_file.write(contents)


def _remove_file_if_exists(file_path: str) -> None:
    """Delete old file from disk when traveller re-uploads."""
    if os.path.exists(file_path):
        os.remove(file_path)


async def upload_document(
    db: Session,
    user: User,
    document_type: str,
    file: UploadFile,
) -> Document:
    """
    Upload a document for the traveller's visa application.

    - Requires an existing visa application
    - Saves file under uploads/applications/{application_id}/
    - Creates or replaces one record per document_type
    - Status starts as PENDING
    """
    application = get_my_application(db, user)
    doc_type = _validate_document_type(document_type)
    extension = _validate_file(file)

    # Folder: uploads/applications/1/
    application_folder = _get_upload_root() / "applications" / str(application.id)
    unique_name = f"{doc_type}_{uuid.uuid4().hex}{extension}"
    file_path = application_folder / unique_name

    # Check if this document type already exists for the application
    existing_document = (
        db.query(Document)
        .filter(
            Document.application_id == application.id,
            Document.document_type == doc_type,
        )
        .first()
    )

    await save_upload_file(file, file_path)

    # Store relative path in DB (easy to serve later)
    relative_path = str(file_path).replace("\\", "/")

    if existing_document:
        _remove_file_if_exists(existing_document.file_url)
        existing_document.file_url = relative_path
        existing_document.status = DocumentStatus.PENDING
        existing_document.rejection_reason = None
        existing_document.uploaded_at = datetime.utcnow()
        create_notification(
            db,
            user_id=user.id,
            message=f"Your {doc_type.replace('_', ' ')} document was re-uploaded and is pending review.",
        )
        db.commit()
        db.refresh(existing_document)
        return existing_document

    new_document = Document(
        application_id=application.id,
        document_type=doc_type,
        file_url=relative_path,
        status=DocumentStatus.PENDING,
        uploaded_at=datetime.utcnow(),
    )
    db.add(new_document)
    create_notification(
        db,
        user_id=user.id,
        message=f"Your {doc_type.replace('_', ' ')} document was uploaded and is pending review.",
    )
    db.commit()
    db.refresh(new_document)
    return new_document


def get_my_documents(db: Session, user: User) -> list[Document]:
    """Return all documents uploaded for the traveller's application."""
    application = get_my_application(db, user)
    return (
        db.query(Document)
        .filter(Document.application_id == application.id)
        .order_by(Document.uploaded_at.desc())
        .all()
    )
