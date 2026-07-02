"""Repository layer – data access for conversations and messages."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.models import ConversationORM, MessageORM
from models.conversation import Conversation
from models.message import Message, MessageRole


class ConversationRepository:
    """CRUD operations for conversations and their messages."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create_conversation(self, user_id: str = "default", title: str | None = None) -> Conversation:
        orm = ConversationORM(user_id=user_id, title=title)
        self._session.add(orm)
        await self._session.flush()
        await self._session.refresh(orm)
        return Conversation.model_validate(orm)

    async def get_conversation(self, conversation_id: UUID) -> Conversation | None:
        result = await self._session.execute(
            select(ConversationORM).where(ConversationORM.id == conversation_id)
        )
        orm = result.scalar_one_or_none()
        return Conversation.model_validate(orm) if orm else None

    async def list_conversations(self, user_id: str = "default", limit: int = 50) -> list[Conversation]:
        result = await self._session.execute(
            select(ConversationORM)
            .where(ConversationORM.user_id == user_id)
            .order_by(ConversationORM.updated_at.desc())
            .limit(limit)
        )
        return [Conversation.model_validate(row) for row in result.scalars().all()]

    async def add_message(
        self,
        conversation_id: UUID,
        role: MessageRole,
        content: str,
        metadata: dict | None = None,
    ) -> Message:
        orm = MessageORM(
            conversation_id=conversation_id,
            role=role.value,
            content=content,
            metadata_=metadata,
        )
        self._session.add(orm)
        await self._session.flush()
        await self._session.refresh(orm)
        return Message(
            id=orm.id,
            conversation_id=orm.conversation_id,
            role=MessageRole(orm.role),
            content=orm.content,
            metadata=orm.metadata_,
            created_at=orm.created_at,
        )

    async def get_messages(
        self,
        conversation_id: UUID,
        limit: int | None = None,
    ) -> list[Message]:
        query = (
            select(MessageORM)
            .where(MessageORM.conversation_id == conversation_id)
            .order_by(MessageORM.created_at.asc())
        )
        if limit:
            query = query.limit(limit)

        result = await self._session.execute(query)
        messages = []
        for orm in result.scalars().all():
            messages.append(
                Message(
                    id=orm.id,
                    conversation_id=orm.conversation_id,
                    role=MessageRole(orm.role),
                    content=orm.content,
                    metadata=orm.metadata_,
                    created_at=orm.created_at,
                )
            )
        return messages

    async def get_conversation_with_messages(
        self, conversation_id: UUID
    ) -> tuple[Conversation | None, list[Message]]:
        result = await self._session.execute(
            select(ConversationORM)
            .options(selectinload(ConversationORM.messages))
            .where(ConversationORM.id == conversation_id)
        )
        orm = result.scalar_one_or_none()
        if not orm:
            return None, []

        conversation = Conversation.model_validate(orm)
        messages = [
            Message(
                id=m.id,
                conversation_id=m.conversation_id,
                role=MessageRole(m.role),
                content=m.content,
                metadata=m.metadata_,
                created_at=m.created_at,
            )
            for m in orm.messages
        ]
        return conversation, messages

    async def delete_conversation(self, conversation_id: UUID) -> bool:
        result = await self._session.execute(
            select(ConversationORM).where(ConversationORM.id == conversation_id)
        )
        orm = result.scalar_one_or_none()
        if not orm:
            return False
        await self._session.delete(orm)
        return True
