"""Conversation memory service – loads and persists chat history."""

from uuid import UUID

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage

from app.config import Settings
from app.logging import get_logger
from database.repository import ConversationRepository
from models.conversation import Conversation
from models.message import Message, MessageRole

logger = get_logger(__name__)

_ROLE_TO_LC = {
    MessageRole.USER: HumanMessage,
    MessageRole.ASSISTANT: AIMessage,
    MessageRole.SYSTEM: SystemMessage,
}


class ConversationMemoryService:
    """Manages conversation lifecycle and message persistence."""

    def __init__(self, repo: ConversationRepository, settings: Settings) -> None:
        self._repo = repo
        self._settings = settings

    async def get_or_create_conversation(
        self, conversation_id: UUID | None, user_id: str = "default"
    ) -> Conversation:
        if conversation_id:
            conversation = await self._repo.get_conversation(conversation_id)
            if conversation:
                return conversation
            logger.warning("conversation_not_found_creating_new", conversation_id=str(conversation_id))

        return await self._repo.create_conversation(user_id=user_id)

    async def load_history(self, conversation_id: UUID) -> list[Message]:
        messages = await self._repo.get_messages(
            conversation_id,
            limit=self._settings.max_conversation_messages,
        )
        logger.debug("loaded_conversation_history", count=len(messages), conversation_id=str(conversation_id))
        return messages

    async def save_user_message(self, conversation_id: UUID, content: str) -> Message:
        return await self._repo.add_message(conversation_id, MessageRole.USER, content)

    async def save_assistant_message(
        self, conversation_id: UUID, content: str, metadata: dict | None = None
    ) -> Message:
        return await self._repo.add_message(
            conversation_id, MessageRole.ASSISTANT, content, metadata=metadata
        )

    def to_langchain_messages(self, messages: list[Message]) -> list[BaseMessage]:
        lc_messages: list[BaseMessage] = []
        for msg in messages:
            if msg.role == MessageRole.TOOL:
                continue
            factory = _ROLE_TO_LC.get(msg.role)
            if factory:
                lc_messages.append(factory(content=msg.content))
        return lc_messages

    async def list_conversations(self, user_id: str = "default") -> list[Conversation]:
        return await self._repo.list_conversations(user_id=user_id)
