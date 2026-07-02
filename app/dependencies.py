"""Dependency injection wiring for FastAPI routes."""

from collections.abc import AsyncGenerator

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings, get_settings
from database.connection import DatabaseManager
from database.repository import ConversationRepository
from memory.conversation_memory import ConversationMemoryService
from rag.retriever import VectorRetriever
from services.chat_service import ChatService
from services.document_service import DocumentService
from services.llm.factory import LLMProviderFactory

_vector_retriever: VectorRetriever | None = None
_llm_factory: LLMProviderFactory | None = None


def get_app_settings() -> Settings:
    return get_settings()


def get_db_manager(request: Request) -> DatabaseManager:
    return request.app.state.db_manager


async def get_db_session(
    db_manager: DatabaseManager = Depends(get_db_manager),
) -> AsyncGenerator[AsyncSession, None]:
    async with db_manager.session() as session:
        yield session


def get_conversation_repository(
    session: AsyncSession = Depends(get_db_session),
) -> ConversationRepository:
    return ConversationRepository(session)


def get_conversation_memory(
    repo: ConversationRepository = Depends(get_conversation_repository),
    settings: Settings = Depends(get_app_settings),
) -> ConversationMemoryService:
    return ConversationMemoryService(repo=repo, settings=settings)


def _ensure_retriever(settings: Settings) -> VectorRetriever:
    """Lazy singleton – binds embeddings once from the configured LLM provider."""
    global _vector_retriever, _llm_factory
    if _vector_retriever is None:
        _llm_factory = LLMProviderFactory(settings=settings)
        _vector_retriever = VectorRetriever(settings=settings)
        _vector_retriever.bind_embeddings(_llm_factory.get_provider().get_embeddings())
    return _vector_retriever


def get_vector_retriever(settings: Settings = Depends(get_app_settings)) -> VectorRetriever:
    return _ensure_retriever(settings)


def get_llm_factory(settings: Settings = Depends(get_app_settings)) -> LLMProviderFactory:
    global _llm_factory
    if _llm_factory is None:
        _ensure_retriever(settings)
    assert _llm_factory is not None
    return _llm_factory


def get_chat_service(
    settings: Settings = Depends(get_app_settings),
    memory: ConversationMemoryService = Depends(get_conversation_memory),
    retriever: VectorRetriever = Depends(get_vector_retriever),
    llm_factory: LLMProviderFactory = Depends(get_llm_factory),
) -> ChatService:
    return ChatService(
        settings=settings,
        memory=memory,
        retriever=retriever,
        llm_factory=llm_factory,
    )


def get_document_service(
    settings: Settings = Depends(get_app_settings),
    retriever: VectorRetriever = Depends(get_vector_retriever),
) -> DocumentService:
    return DocumentService(settings=settings, retriever=retriever)
