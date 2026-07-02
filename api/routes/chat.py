"""Chat API routes – sync and streaming endpoints."""

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from api.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ConversationListResponse,
    ConversationSummary,
)
from app.dependencies import get_chat_service
from services.chat_service import ChatService

router = APIRouter(prefix="/chat")


@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    chat_service: ChatService = Depends(get_chat_service),
) -> ChatResponse | StreamingResponse:
    """Send a message and receive an assistant reply (JSON or SSE stream)."""
    if request.stream:
        return StreamingResponse(
            chat_service.stream_chat(
                message=request.message,
                conversation_id=request.conversation_id,
                user_id=request.user_id,
                use_rag=request.use_rag,
            ),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )

    response, conversation = await chat_service.chat(
        message=request.message,
        conversation_id=request.conversation_id,
        user_id=request.user_id,
        use_rag=request.use_rag,
    )
    return ChatResponse(conversation_id=conversation.id, message=response)


@router.get("/conversations", response_model=ConversationListResponse)
async def list_conversations(
    user_id: str = "default",
    chat_service: ChatService = Depends(get_chat_service),
) -> ConversationListResponse:
    conversations = await chat_service.list_conversations(user_id=user_id)
    return ConversationListResponse(
        conversations=[ConversationSummary.model_validate(c) for c in conversations]
    )
