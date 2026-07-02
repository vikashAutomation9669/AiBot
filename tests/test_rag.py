"""Tests for PDF chunking."""

from langchain_core.documents import Document

from app.config import Settings
from rag.chunker import chunk_documents


class TestChunker:
    def test_splits_long_document(self):
        settings = Settings(CHUNK_SIZE=100, CHUNK_OVERLAP=20)
        text = "word " * 200
        docs = [Document(page_content=text, metadata={"source": "test.pdf", "page": 1})]
        chunks = chunk_documents(docs, settings)
        assert len(chunks) > 1
        assert all(c.metadata["source"] == "test.pdf" for c in chunks)

    def test_preserves_short_document(self):
        settings = Settings(CHUNK_SIZE=1000, CHUNK_OVERLAP=200)
        docs = [Document(page_content="Short text.", metadata={"source": "a.pdf", "page": 1})]
        chunks = chunk_documents(docs, settings)
        assert len(chunks) == 1
