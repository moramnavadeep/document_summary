"""
Documents Router.
Handles multipart PDF upload, asynchronous ingestion dispatch, status polling, and retrieval.
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
import uuid
import shutil
from pathlib import Path

from ...core.database import get_db
from ...core.deps import get_current_user
from ...models.document import Document, DocumentPage
from ...schemas.document import DocumentResponse, DocumentPageResponse
from ...workers.document_processor import process_document_background

router = APIRouter(prefix="/documents", tags=["documents"])
UPLOAD_DIR = Path("./uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    doc_id = uuid.uuid4()
    file_path = UPLOAD_DIR / f"{doc_id}_{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    file_size = file_path.stat().st_size

    doc = Document(
        id=doc_id,
        user_id=uuid.UUID(current_user["user_id"]),
        title=file.filename.replace(".pdf", ""),
        filename=file.filename,
        file_size_bytes=file_size,
        mime_type=file.content_type or "application/pdf",
        storage_path=str(file_path),
        status="pending",
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    # Trigger asynchronous processing pipeline
    background_tasks.add_task(process_document_background, str(doc_id), str(file_path))

    return doc


@router.get("", response_model=List[DocumentResponse])
async def list_documents(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(select(Document).where(Document.user_id == uuid.UUID(current_user["user_id"])))
    return result.scalars().all()


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(select(Document).where(Document.id == document_id))
    doc = result.scalars().first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.get("/{document_id}/pages", response_model=List[DocumentPageResponse])
async def get_document_pages(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    result = await db.execute(select(DocumentPage).where(DocumentPage.document_id == document_id).order_by(DocumentPage.page_number))
    return result.scalars().all()
