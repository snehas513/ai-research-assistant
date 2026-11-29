from pathlib import Path
from uuid import uuid4
from app.chunking import chunk_text
from app.embedding import generate_embedding
import fitz
from fastapi import APIRouter, UploadFile, File, HTTPException

from fastapi import Depends
from sqlalchemy.orm import Session
from sqlalchemy.exc import OperationalError
from sqlalchemy import desc

from app.database import get_db
from app.models import Document, DocumentChunk
from uuid import uuid4, UUID


MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

router = APIRouter(prefix="/documents", tags=["Documents"])

STORAGE_DIR = Path("/app/storage/documents")
STORAGE_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload")
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="PDF file size cannot exceed 10 MB"
        )

    document_id = uuid4()
    file_path = STORAGE_DIR / f"{document_id}.pdf"

    try:
        with fitz.open(stream=content, filetype="pdf") as pdf:

            all_chunks = []
            extracted_pages = []

            for page_number, page in enumerate(pdf, start=1):
                page_text = page.get_text()
                extracted_pages.append(page_text)

                page_chunks = chunk_text(
                    page_text,
                    page_number=page_number
                )

                for chunk in page_chunks:
                    chunk["chunk_index"] = len(all_chunks)
                    all_chunks.append(chunk)
    
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid or unreadable PDF"
        )

    try:
        for chunk in all_chunks:
            chunk["embedding"] = generate_embedding(chunk["content"])

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Embedding service is unavailable. Please try again later."
        )

    extracted_text = "\n".join(extracted_pages)

    if not extracted_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No extractable text found in PDF"
        )

    file_path.write_bytes(content)

    document = Document(
        id=document_id,
        filename=file.filename,
        storage_path=str(file_path),
        file_size_bytes=len(content),
        status="processed"
    )

    chunk_records = []

    for chunk in all_chunks:
        chunk_record = DocumentChunk(
            document_id=document_id,
            content=chunk["content"],
            page_number=chunk["page_number"],
            chunk_index=chunk["chunk_index"],
            embedding=chunk["embedding"]
        )

        chunk_records.append(chunk_record)

    try:
        db.add(document)
        db.add_all(chunk_records)
        db.commit()
        db.refresh(document)

    except OperationalError:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=503,
            detail="Database service is unavailable. Please try again later."
        )

    except Exception:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Failed to save document"
        )

    return {
        "document_id": str(document.id),
        "filename": file.filename,
        "size": len(content),
        "storage_path": str(file_path),
        # "extracted_text": extracted_text,
        "total_chunks": len(all_chunks)
    }

@router.get("/")
def get_documents(db: Session = Depends(get_db)):
    try:
        documents = (
            db.query(Document)
            .order_by(desc(Document.created_at))
            .all()
        )

        return [
            {
                "document_id": str(document.id),
                "filename": document.filename,
                "size": document.file_size_bytes,
                "status": document.status
            }
            for document in documents
        ]

    except OperationalError:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Database service is unavailable. Please try again later."
        )

@router.delete("/{document_id}")
def delete_document(
    document_id: UUID,
    db: Session = Depends(get_db)
):
    document = (
        db.query(Document)
        .filter(Document.id == document_id)
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    file_path = STORAGE_DIR / f"{document.id}.pdf"

    try:
        db.delete(document)
        db.commit()

    except OperationalError:
        db.rollback()
        raise HTTPException(
            status_code=503,
            detail="Database service is unavailable. Please try again later."
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to delete document"
        )

    # Delete the physical PDF after the database transaction succeeds.
    storage_file_deleted = True

    try:
        file_path.unlink(missing_ok=True)
    except OSError:
        storage_file_deleted = False

    return {
        "message": "Document deleted successfully",
        "document_id": str(document_id),
        "storage_file_deleted": storage_file_deleted
    }