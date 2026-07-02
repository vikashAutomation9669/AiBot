"""Chat orchestration service – memory, RAG, agent, and streaming."""

import json
from collections.abc import AsyncIterator
from uuid import UUID

from langchain_core.messages import HumanMessage

from agents.graph import ChatAgent
from app.config import Settings
from app.logging import get_logger
from memory.conversation_memory import ConversationMemoryService
from models.conversation import Conversation
from rag.retriever import VectorRetriever
from services.llm.factory import LLMProviderFactory

logger = get_logger(__name__)


def _friendly_error_message(exc: Exception) -> str:
    """Map exceptions to user-facing chat error messages."""
    name = type(exc).__name__
    text = str(exc)
    if "insufficient_quota" in text or "RateLimitError" in name or "429" in text:
        return (
            "OpenAI quota exceeded. Add billing at https://platform.openai.com/account/billing "
            "or set LLM_PROVIDER=ollama in .env to use the free local model."
        )
    if "AuthenticationError" in name or "invalid_api_key" in text:
        return "Invalid OpenAI API key. Check OPENAI_API_KEY in your .env file."
    return f"Chat failed: {exc}"


class ChatService:
    """Coordinates chat flow: memory → RAG → agent → persistence."""

    def __init__(
        self,
        settings: Settings,
        memory: ConversationMemoryService,
        retriever: VectorRetriever,
        llm_factory: LLMProviderFactory,
    ) -> None:
        self._settings = settings
        self._memory = memory
        self._retriever = retriever
        self._llm_factory = llm_factory

        provider = llm_factory.get_provider()
        if retriever._embeddings is None:  # noqa: SLF001
            retriever.bind_embeddings(provider.get_embeddings())
        self._agent = ChatAgent(provider, settings)

    async def chat(
        self,
        message: str,
        conversation_id: UUID | None = None,
        user_id: str = "default",
        use_rag: bool = True,
    ) -> tuple[str, Conversation]:
        """Process a chat message and return the assistant reply."""
        conversation = await self._memory.get_or_create_conversation(conversation_id, user_id)
        await self._memory.save_user_message(conversation.id, message)

        history = await self._memory.load_history(conversation.id)
        lc_history = self._memory.to_langchain_messages(history[:-1])
        lc_messages = [*lc_history, HumanMessage(content=message)]

        rag_context = ""
        if use_rag:
            docs = self._retriever.similarity_search(message)
            rag_context = self._retriever.format_context(docs)

        response = await self._agent.invoke(lc_messages, rag_context=rag_context)

        metadata = {
            "rag_used": bool(rag_context),
            "model": self._llm_factory.get_provider().model_name,
        }
        await self._memory.save_assistant_message(conversation.id, response, metadata=metadata)

        logger.info(
            "chat_completed",
            conversation_id=str(conversation.id),
            rag_used=bool(rag_context),
        )
        return response, conversation

    async def stream_chat(
        self,
        message: str,
        conversation_id: UUID | None = None,
        user_id: str = "default",
        use_rag: bool = True,
    ) -> AsyncIterator[str]:
        """Stream SSE-formatted events for a chat response."""
        try:
            conversation = await self._memory.get_or_create_conversation(conversation_id, user_id)
            await self._memory.save_user_message(conversation.id, message)

            history = await self._memory.load_history(conversation.id)
            lc_history = self._memory.to_langchain_messages(history[:-1])
            lc_messages = [*lc_history, HumanMessage(content=message)]

            rag_context = ""
            if use_rag:
                docs = self._retriever.similarity_search(message)
                rag_context = self._retriever.format_context(docs)

            yield self._sse_event("conversation", {"conversation_id": str(conversation.id)})

            full_response: list[str] = []
            async for token in self._agent.stream_tokens(lc_messages, rag_context=rag_context):
                full_response.append(token)
                yield self._sse_event("token", {"content": token})

            complete = "".join(full_response)
            metadata = {
                "rag_used": bool(rag_context),
                "model": self._llm_factory.get_provider().model_name,
            }
            await self._memory.save_assistant_message(conversation.id, complete, metadata=metadata)

            yield self._sse_event("done", {"content": complete})
            logger.info("stream_chat_completed", conversation_id=str(conversation.id))
        except Exception as exc:
            logger.error("stream_chat_failed", error=str(exc))
            yield self._sse_event("error", {"message": _friendly_error_message(exc)})

    @staticmethod
    def _sse_event(event: str, data: dict) -> str:
        return f"event: {event}\ndata: {json.dumps(data)}\n\n"

    async def list_conversations(self, user_id: str = "default") -> list[Conversation]:
        return await self._memory.list_conversations(user_id)
