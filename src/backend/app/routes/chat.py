"""Chat endpoints with RAG-powered responses."""

import json
from typing import AsyncGenerator

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from app.routes.auth import get_current_user
from app.schemas.chat import (
    ChatMessageRequest,
    ChatMessageResponse,
    ConversationListResponse,
    ConversationResponse,
    SourceCitation,
)

router = APIRouter()


@router.get("/conversations", response_model=ConversationListResponse)
async def list_conversations(user=Depends(get_current_user)):
    from app.services.database import get_user_conversations

    conversations = await get_user_conversations(user.id)
    return ConversationListResponse(conversations=conversations)


@router.post("/message", response_model=ChatMessageResponse)
async def send_message(request: ChatMessageRequest, user=Depends(get_current_user)):
    from app.services.rag import process_query

    result = await process_query(
        query=request.message,
        conversation_id=request.conversation_id,
        user_id=user.id,
        mode=request.mode,
        filters=request.filters,
        attached_document_ids=request.attached_document_ids,
    )
    return result


@router.post("/message/stream")
async def send_message_stream(
    request: ChatMessageRequest, user=Depends(get_current_user)
):
    """Stream response via Server-Sent Events."""
    from app.services.rag import process_query_stream

    async def event_generator() -> AsyncGenerator[str, None]:
        async for chunk in process_query_stream(
            query=request.message,
            conversation_id=request.conversation_id,
            user_id=user.id,
            mode=request.mode,
            filters=request.filters,
            attached_document_ids=request.attached_document_ids,
        ):
            yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(conversation_id: int, user=Depends(get_current_user)):
    from app.services.database import get_conversation_with_messages

    conversation = await get_conversation_with_messages(conversation_id, user.id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversa não encontrada")
    return conversation
