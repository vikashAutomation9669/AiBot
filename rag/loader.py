"""PDF document loader using PyPDF."""

import io
from pathlib import Path

from langchain_core.documents import Document
from pypdf import PdfReader

from app.logging import get_logger

logger = get_logger(__name__)


def load_pdf_bytes(content: bytes, source_name: str) -> list[Document]:
    """Extract text from PDF bytes and return LangChain Document objects."""
    reader = PdfReader(io.BytesIO(content))
    documents: list[Document] = []

    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            documents.append(
                Document(
                    page_content=text.strip(),
                    metadata={"source": source_name, "page": page_num},
                )
            )

    logger.info("pdf_loaded", source=source_name, pages=len(documents))
    return documents


def load_pdf_file(path: Path) -> list[Document]:
    """Load a PDF from disk."""
    content = path.read_bytes()
    return load_pdf_bytes(content, source_name=path.name)
