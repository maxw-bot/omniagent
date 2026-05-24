"""聊天 API 端点 — SSE 流式发送 + 对话 CRUD。"""
import json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db, client_factory, get_rag_engine, require_auth
from app.models.schemas import (
    ChatSendRequest, ChatSendResponse,
    ConversationUpdateRequest,
)
from app.services.conversation_service import ConversationService
from app.services.chat_service import ChatService

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/send")
async def send_message(req: ChatSendRequest, db: AsyncSession = Depends(get_db),
                       _=Depends(require_auth)):
    conv_service = ConversationService(db)
    chat_service = ChatService(conv_service, client_factory, get_rag_engine())

    if req.stream:
        async def event_stream():
            async for event, data in chat_service.stream_chat(
                message=req.message,
                model=req.model,
                mode=req.mode,
                conversation_id=req.conversation_id,
                rag_enabled=req.rag_enabled,
                temperature=req.temperature,
                max_tokens=req.max_tokens,
            ):
                payload = json.dumps(data, ensure_ascii=False)
                yield f"event: {event}\ndata: {payload}\n\n"

        return StreamingResponse(
            event_stream(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )
    else:
        conv_service2 = ConversationService(db)
        chat_service2 = ChatService(conv_service2, client_factory, get_rag_engine())
        full_content = ""
        conversation_id = None
        model_used = None
        tokens = None
        cost = None

        async for event, data in chat_service2.stream_chat(
            message=req.message, model=req.model, mode=req.mode,
            conversation_id=req.conversation_id,
            rag_enabled=req.rag_enabled,
            temperature=req.temperature, max_tokens=req.max_tokens,
        ):
            if event == "message_start":
                conversation_id = data["conversation_id"]
            elif event == "delta":
                full_content += data["content"]
            elif event == "message_stop":
                model_used = data["model_used"]
                tokens = data["tokens"]
                cost = data["cost"]

        return ChatSendResponse(
            conversation_id=conversation_id or "",
            message_id="",
            content=full_content,
            model_used=model_used,
            tokens=tokens,
            cost=cost,
        )


@router.get("/conversations")
async def list_conversations(limit: int = 50, offset: int = 0,
                              db: AsyncSession = Depends(get_db),
                              _=Depends(require_auth)):
    service = ConversationService(db)
    return await service.list_conversations(limit, offset)


@router.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str, db: AsyncSession = Depends(get_db),
                           _=Depends(require_auth)):
    service = ConversationService(db)
    detail = await service.get_conversation_detail(conversation_id)
    if not detail:
        raise HTTPException(status_code=404, detail="对话不存在")
    return detail


@router.delete("/conversations/{conversation_id}", status_code=204)
async def delete_conversation(conversation_id: str, db: AsyncSession = Depends(get_db),
                              _=Depends(require_auth)):
    service = ConversationService(db)
    if not await service.delete_conversation(conversation_id):
        raise HTTPException(status_code=404, detail="对话不存在")


@router.patch("/conversations/{conversation_id}")
async def update_conversation(conversation_id: str, req: ConversationUpdateRequest,
                              db: AsyncSession = Depends(get_db),
                              _=Depends(require_auth)):
    service = ConversationService(db)
    conv = await service.update_conversation(conversation_id, req.title)
    if not conv:
        raise HTTPException(status_code=404, detail="对话不存在")
    return conv.to_dict()
