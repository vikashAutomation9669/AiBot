"""Conversation domain model."""

from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class Conversation(BaseModel):
    """A chat session owned by a user."""

    id: UUID = Field(default_factory=uuid4)
    user_id: str = Field(default="default")
    title: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"from_attributes": True}
