"""Abstract LLM provider interface for swappable backends."""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.embeddings import Embeddings


class LLMProvider(ABC):
    """Contract that every LLM backend must implement."""

    @abstractmethod
    def get_chat_model(self, *, streaming: bool = False, temperature: float = 0.7) -> BaseChatModel:
        """Return a LangChain chat model bound to this provider."""

    @abstractmethod
    def get_embeddings(self) -> Embeddings:
        """Return an embeddings model for vector search."""

    @abstractmethod
    async def stream_completion(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        """Stream raw text tokens from the provider SDK (bypasses LangChain for SSE)."""

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Human-readable model identifier."""
