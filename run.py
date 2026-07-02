"""Application entry point for uvicorn."""

from app.config import get_settings
from app.main import create_app

settings = get_settings()
app = create_app(settings)
