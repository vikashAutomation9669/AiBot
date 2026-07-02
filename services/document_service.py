"""Document ingestion service – PDF upload and ChromaDB indexing."""

from dataclasses import dataclass

from app.config import Settings
from app.logging import get_logger
from rag.chunker import chunk_documents
from rag.loader import load_pdf_bytes
from rag.retriever import VectorRetriever

logger = get_logger(__name__)


@dataclass
class IngestResult:
    """Result of a document ingestion operation."""

    filename: str
    pages: int
    chunks: int
    document_ids: list[str]


class DocumentService:
    """Handles PDF upload, chunking, and vector indexing."""

    def __init__(self, settings: Settings, retriever: VectorRetriever) -> None:
        self._settings = settings
        self._retriever = retriever

    def ingest_pdf(self, content: bytes, filename: str) -> IngestResult:
        """Load, chunk, and index a PDF into ChromaDB."""
        documents = load_pdf_bytes(content, source_name=filename)
        if not documents:
            raise ValueError(f"No text could be extracted from '{filename}'")

        chunks = chunk_documents(documents, self._settings)
        doc_ids = self._retriever.add_documents(chunks)

        result = IngestResult(
            filename=filename,
            pages=len(documents),
            chunks=len(chunks),
            document_ids=doc_ids,
        )
        logger.info(
            "pdf_ingested",
            filename=filename,
            pages=result.pages,
            chunks=result.chunks,
        )
        return result

    def get_index_stats(self) -> dict:
        return {
            "collection": self._settings.chroma_collection_name,
            "chunk_count": self._retriever.collection_count(),
        }
