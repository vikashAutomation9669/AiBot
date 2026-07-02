"""ChromaDB vector store wrapper for document retrieval."""

from pathlib import Path

import chromadb
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from app.config import Settings
from app.logging import get_logger

logger = get_logger(__name__)


class VectorRetriever:
    """Manages ChromaDB persistence and similarity search."""

    def __init__(self, settings: Settings, embeddings: Embeddings | None = None) -> None:
        self._settings = settings
        self._embeddings = embeddings
        self._vectorstore: Chroma | None = None

    def bind_embeddings(self, embeddings: Embeddings) -> None:
        """Late-bind embeddings from the LLM provider."""
        self._embeddings = embeddings
        self._vectorstore = None

    @property
    def vectorstore(self) -> Chroma:
        if self._embeddings is None:
            raise RuntimeError("Embeddings not bound – call bind_embeddings() first")

        if self._vectorstore is None:
            persist_dir = Path(self._settings.chroma_persist_dir)
            persist_dir.mkdir(parents=True, exist_ok=True)

            client = chromadb.PersistentClient(path=str(persist_dir))
            self._vectorstore = Chroma(
                client=client,
                collection_name=self._settings.chroma_collection_name,
                embedding_function=self._embeddings,
            )
            logger.info(
                "chromadb_initialized",
                persist_dir=str(persist_dir),
                collection=self._settings.chroma_collection_name,
            )
        return self._vectorstore

    def add_documents(self, documents: list[Document]) -> list[str]:
        """Index document chunks and return assigned IDs."""
        ids = self.vectorstore.add_documents(documents)
        logger.info("documents_indexed", count=len(ids))
        return ids

    def similarity_search(self, query: str, k: int | None = None) -> list[Document]:
        """Retrieve top-k relevant chunks for a query."""
        if self.collection_count() == 0:
            logger.debug("similarity_search_skipped", reason="empty_collection")
            return []

        k = k or self._settings.rag_top_k
        try:
            results = self.vectorstore.similarity_search(query, k=k)
            logger.debug("similarity_search", query=query[:80], results=len(results))
            return results
        except Exception as exc:
            logger.warning("similarity_search_failed", error=str(exc))
            return []

    def format_context(self, documents: list[Document]) -> str:
        """Format retrieved documents into a single context string."""
        if not documents:
            return ""
        parts = []
        for i, doc in enumerate(documents, start=1):
            source = doc.metadata.get("source", "unknown")
            page = doc.metadata.get("page", "?")
            parts.append(f"[{i}] (source: {source}, page: {page})\n{doc.page_content}")
        return "\n\n".join(parts)

    def collection_count(self) -> int:
        """Return the number of indexed chunks."""
        try:
            return self.vectorstore._collection.count()  # noqa: SLF001
        except Exception:
            return 0
