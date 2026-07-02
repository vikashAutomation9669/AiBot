"""Document upload and RAG index management routes."""

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from api.schemas.documents import DocumentUploadResponse, IndexStatsResponse
from app.dependencies import get_document_service
from services.document_service import DocumentService

router = APIRouter(prefix="/documents")

MAX_UPLOAD_BYTES = 20 * 1024 * 1024  # 20 MB


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    document_service: DocumentService = Depends(get_document_service),
) -> DocumentUploadResponse:
    """Upload a PDF, chunk it, and index into ChromaDB for RAG retrieval."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds 20 MB limit")
    if not content:
        raise HTTPException(status_code=400, detail="Empty file")

    try:
        result = document_service.ingest_pdf(content, file.filename)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return DocumentUploadResponse(
        filename=result.filename,
        pages=result.pages,
        chunks=result.chunks,
        document_ids=result.document_ids,
    )


@router.get("/stats", response_model=IndexStatsResponse)
async def index_stats(
    document_service: DocumentService = Depends(get_document_service),
) -> IndexStatsResponse:
    stats = document_service.get_index_stats()
    return IndexStatsResponse(**stats)
