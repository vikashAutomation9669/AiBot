"""Tests for application configuration."""

from app.config import Settings


class TestSettings:
    def test_defaults(self):
        settings = Settings()
        assert settings.app_name == "AI Chatbot"
        assert settings.llm_provider == "ollama"
        assert settings.rag_top_k == 4

    def test_database_url_normalization(self):
        settings = Settings(DATABASE_URL="postgresql://user:pass@localhost/db")
        assert settings.database_url.startswith("postgresql+asyncpg://")

    def test_is_production(self):
        dev = Settings(APP_ENV="development")
        prod = Settings(APP_ENV="production")
        assert not dev.is_production
        assert prod.is_production
