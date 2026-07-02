"""Document upload API schemas."""

from pydantic import BaseModel


class DocumentUploadResponse(BaseModel):
    filename: str
    pages: int
    chunks: int
    document_ids: list[str]
    message: str = "Document indexed successfully"


class IndexStatsResponse(BaseModel):
    collection: str
    chunk_count: int
