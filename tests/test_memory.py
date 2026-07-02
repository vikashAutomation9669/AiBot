"""Tests for conversation memory service."""

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from app.config import Settings
from memory.conversation_memory import ConversationMemoryService
from models.conversation import Conversation
from models.message import Message, MessageRole


@pytest.fixture
def memory_service():
    repo = AsyncMock()
    settings = Settings()
    return ConversationMemoryService(repo=repo, settings=settings), repo


@pytest.mark.asyncio
async def test_get_or_create_existing(memory_service):
    service, repo = memory_service
    conv_id = uuid4()
    existing = Conversation(id=conv_id, user_id="user1")
    repo.get_conversation.return_value = existing

    result = await service.get_or_create_conversation(conv_id)
    assert result.id == conv_id
    repo.create_conversation.assert_not_called()


@pytest.mark.asyncio
async def test_get_or_create_new(memory_service):
    service, repo = memory_service
    new_conv = Conversation(user_id="default")
    repo.get_conversation.return_value = None
    repo.create_conversation.return_value = new_conv

    result = await service.get_or_create_conversation(None)
    assert result.user_id == "default"
    repo.create_conversation.assert_called_once()


@pytest.mark.asyncio
async def test_to_langchain_messages(memory_service):
    service, _ = memory_service
    conv_id = uuid4()
    messages = [
        Message(conversation_id=conv_id, role=MessageRole.USER, content="Hi"),
        Message(conversation_id=conv_id, role=MessageRole.ASSISTANT, content="Hello!"),
    ]
    lc = service.to_langchain_messages(messages)
    assert len(lc) == 2
    assert lc[0].content == "Hi"
    assert lc[1].content == "Hello!"
