"""Ollama LLM provider – free local models, no API key required."""

from collections.abc import AsyncIterator

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.embeddings import Embeddings
from langchain_ollama import ChatOllama, OllamaEmbeddings

from app.config import Settings
from services.llm.base import LLMProvider


class OllamaProvider(LLMProvider):
    """Local Ollama-backed chat and embedding provider."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    @property
    def model_name(self) -> str:
        return self._settings.ollama_model

    def _ollama_kwargs(self) -> dict:
        return {
            "model": self._settings.ollama_model,
            "base_url": self._settings.ollama_base_url,
            "num_ctx": self._settings.ollama_num_ctx,
            "num_predict": self._settings.ollama_num_predict,
            "keep_alive": self._settings.ollama_keep_alive,
        }

    def get_chat_model(self, *, streaming: bool = False, temperature: float = 0.7) -> BaseChatModel:
        return ChatOllama(
            **self._ollama_kwargs(),
            temperature=temperature,
        )

    def get_embeddings(self) -> Embeddings:
        return OllamaEmbeddings(
            model=self._settings.ollama_embedding_model,
            base_url=self._settings.ollama_base_url,
        )

    async def stream_completion(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        llm = ChatOllama(**self._ollama_kwargs(), temperature=temperature)
        async for chunk in llm.astream(messages):
            if chunk.content:
                text = chunk.content if isinstance(chunk.content, str) else str(chunk.content)
                yield text
