"""Factory for creating LLM providers based on configuration."""

from app.config import Settings
from services.llm.base import LLMProvider
from services.llm.ollama_provider import OllamaProvider
from services.llm.openai_provider import OpenAIProvider


class LLMProviderFactory:
    """Select and instantiate the configured LLM provider."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._provider: LLMProvider | None = None

    def get_provider(self) -> LLMProvider:
        if self._provider is None:
            self._provider = self._create_provider()
        return self._provider

    def _create_provider(self) -> LLMProvider:
        match self._settings.llm_provider:
            case "openai":
                return OpenAIProvider(self._settings)
            case "ollama":
                return OllamaProvider(self._settings)
            case _:
                raise ValueError(f"Unsupported LLM provider: {self._settings.llm_provider}")
