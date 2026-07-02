"""OpenAI LLM provider implementation."""

from collections.abc import AsyncIterator

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.embeddings import Embeddings
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from openai import AsyncOpenAI

from app.config import Settings
from services.llm.base import LLMProvider


class OpenAIProvider(LLMProvider):
    """OpenAI-backed chat and embedding provider."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = AsyncOpenAI(api_key=settings.openai_api_key)

    @property
    def model_name(self) -> str:
        return self._settings.openai_model

    def get_chat_model(self, *, streaming: bool = False, temperature: float = 0.7) -> BaseChatModel:
        return ChatOpenAI(
            model=self._settings.openai_model,
            api_key=self._settings.openai_api_key,
            temperature=temperature,
            streaming=streaming,
        )

    def get_embeddings(self) -> Embeddings:
        return OpenAIEmbeddings(
            model=self._settings.openai_embedding_model,
            api_key=self._settings.openai_api_key,
        )

    async def stream_completion(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        stream = await self._client.chat.completions.create(
            model=self._settings.openai_model,
            messages=messages,  # type: ignore[arg-type]
            temperature=temperature,
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta
