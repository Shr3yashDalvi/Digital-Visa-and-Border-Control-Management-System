"""
Document upload routes for travellers.
"""

from typing import List

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_traveller
from app.models.user import User
from app.schemas.document import DocumentResponse
from app.services.document_service import get_my_documents, upload_document

router = APIRouter()


@router.post("/upload", response_model=DocumentResponse, status_code=201)
async def upload_my_document(
    document_type: str = Form(
        ...,
        description="passport | photo | insurance | ticket | hotel | bank_statement",
        examples=["passport"],
    ),
    file: UploadFile = File(..., description="PDF, JPG, JPEG, or PNG file"),
    current_user: User = Depends(require_traveller),
    db: Session = Depends(get_db),
):
    """
    Upload a document for the traveller's visa application.

    - Must apply for visa first (Phase 6)
    - File is saved in uploads/applications/{application_id}/
    - Document status starts as PENDING
    - Re-uploading same document_type replaces the old file
    """
    document = await upload_document(db, current_user, document_type, file)
    return document


@router.get("/my-documents", response_model=List[DocumentResponse])
def list_my_documents(
    current_user: User = Depends(require_traveller),
    db: Session = Depends(get_db),
):
    """List all documents uploaded by the logged-in traveller."""
    documents = get_my_documents(db, current_user)
    return documents
