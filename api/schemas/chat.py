"""Chat API schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=32000)
    conversation_id: UUID | None = None
    user_id: str = Field(default="default", max_length=255)
    use_rag: bool = True
    stream: bool = False


class ChatResponse(BaseModel):
    conversation_id: UUID
    message: str
    role: str = "assistant"


class ConversationSummary(BaseModel):
    id: UUID
    user_id: str
    title: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ConversationListResponse(BaseModel):
    conversations: list[ConversationSummary]
