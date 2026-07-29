"""Document management endpoints."""

import hashlib
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Query, Response, UploadFile

from app.config import settings
from app.routes.auth import get_current_user
from app.schemas.documents import (
    DocumentListResponse,
    DocumentResponse,
    DocumentMetadataUpdate,
)

router = APIRouter()

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt", "html", "odt"}


@router.post("/upload", response_model=DocumentResponse, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    client_name: str | None = Query(None),
    case_number: str | None = Query(None),
    doc_type: str | None = Query(None),
    tags: str | None = Query(None, description="Comma-separated tags"),
    user=Depends(get_current_user),
):
    # Sanitize filename: strip path components to prevent path traversal in DB records
    safe_filename = Path(file.filename).name if file.filename else ""

    # Validate extension
    ext = Path(safe_filename).suffix.lstrip(".").lower() if safe_filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Formato não suportado: .{ext}. Use: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    # Validate size
    content = await file.read()
    if len(content) > settings.max_file_size_mb * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail=f"Arquivo excede o limite de {settings.max_file_size_mb}MB",
        )

    # Compute hash for deduplication
    file_hash = hashlib.sha256(content).hexdigest()

    from app.services.database import get_document_by_hash, create_document

    existing = await get_document_by_hash(file_hash)
    if existing:
        raise HTTPException(
            status_code=409,
            detail="Documento já existe no acervo",
        )

    # Save file
    upload_path = Path(settings.upload_dir) / f"{file_hash}.{ext}"
    upload_path.parent.mkdir(parents=True, exist_ok=True)
    upload_path.write_bytes(content)

    # Create database record
    tag_list = [t.strip() for t in tags.split(",")] if tags else []
    document = await create_document(
        filename=safe_filename,
        file_path=str(upload_path),
        file_hash=file_hash,
        size=len(content),
        mime_type=file.content_type,
        uploaded_by=user.id,
        client_name=client_name,
        case_number=case_number,
        doc_type=doc_type,
        tags=tag_list,
    )

    # Queue for processing
    from app.services.ingestion import queue_document_processing

    await queue_document_processing(document.id)

    return document


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    client_name: str | None = None,
    case_number: str | None = None,
    doc_type: str | None = None,
    status: str | None = None,
    q: str | None = None,
    user=Depends(get_current_user),
):
    from app.services.database import list_documents as db_list_documents

    result = await db_list_documents(
        page=page,
        per_page=per_page,
        client_name=client_name,
        case_number=case_number,
        doc_type=doc_type,
        status=status,
        search_query=q,
        user_id=user.id,
        user_role=user.role,
    )
    return result


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: int, user=Depends(get_current_user)):
    from app.services.database import get_document_by_id

    doc = await get_document_by_id(document_id, user_id=user.id, user_role=user.role)
    if not doc:
        raise HTTPException(status_code=404, detail="Documento não encontrado")
    return doc


@router.patch("/{document_id}/metadata", response_model=DocumentResponse)
async def update_document_metadata(
    document_id: int,
    metadata: DocumentMetadataUpdate,
    user=Depends(get_current_user),
):
    from app.services.database import update_document_metadata as db_update

    doc = await db_update(document_id, metadata, user_id=user.id, user_role=user.role)
    if not doc:
        raise HTTPException(status_code=404, detail="Documento não encontrado")
    return doc


@router.delete("/{document_id}", status_code=204)
async def delete_document(document_id: int, user=Depends(get_current_user)):
    from app.services.database import delete_document as db_delete

    deleted = await db_delete(document_id, user_id=user.id, user_role=user.role)
    if not deleted:
        raise HTTPException(status_code=404, detail="Documento não encontrado")
    return Response(status_code=204)
