"""对话 CRUD 服务。"""
import re
from typing import List, Optional
from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.database import Conversation, Message


class ConversationService:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_conversation(self, title: str = "新对话", mode: str = "chat") -> Conversation:
        conv = Conversation(title=title, mode=mode)
        self.db.add(conv)
        await self.db.commit()
        await self.db.refresh(conv)
        return conv

    async def get_or_create(self, conversation_id: Optional[str], mode: str = "chat") -> Conversation:
        if conversation_id:
            result = await self.db.execute(select(Conversation).where(Conversation.id == conversation_id))
            conv = result.scalar_one_or_none()
            if conv:
                return conv
        return await self.create_conversation(mode=mode)

    async def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        result = await self.db.execute(select(Conversation).where(Conversation.id == conversation_id))
        return result.scalar_one_or_none()

    async def list_conversations(self, limit: int = 50, offset: int = 0) -> dict:
        total_result = await self.db.execute(select(func.count(Conversation.id)))
        total = total_result.scalar()

        result = await self.db.execute(
            select(Conversation).order_by(Conversation.updated_at.desc()).offset(offset).limit(limit)
        )
        conversations = result.scalars().all()

        items = []
        for conv in conversations:
            msg_count = await self.db.execute(
                select(func.count(Message.id)).where(Message.conversation_id == conv.id)
            )
            count = msg_count.scalar()

            last_msg = await self.db.execute(
                select(Message).where(Message.conversation_id == conv.id)
                .order_by(Message.created_at.desc()).limit(1)
            )
            last = last_msg.scalar_one_or_none()
            preview = last.content[:80] + "..." if last and len(last.content) > 80 else (last.content if last else None)

            items.append({
                "id": conv.id,
                "title": conv.title,
                "mode": conv.mode,
                "last_message_preview": preview,
                "message_count": count,
                "created_at": conv.created_at.isoformat() if conv.created_at else None,
                "updated_at": conv.updated_at.isoformat() if conv.updated_at else None,
            })

        return {"conversations": items, "total": total}

    async def get_conversation_detail(self, conversation_id: str) -> Optional[dict]:
        conv = await self.get_conversation(conversation_id)
        if not conv:
            return None

        result = await self.db.execute(
            select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at)
        )
        messages = [m.to_dict() for m in result.scalars().all()]

        return {
            "id": conv.id,
            "title": conv.title,
            "mode": conv.mode,
            "messages": messages,
            "created_at": conv.created_at.isoformat() if conv.created_at else None,
            "updated_at": conv.updated_at.isoformat() if conv.updated_at else None,
        }

    async def delete_conversation(self, conversation_id: str) -> bool:
        conv = await self.get_conversation(conversation_id)
        if not conv:
            return False
        await self.db.delete(conv)
        await self.db.commit()
        return True

    async def update_conversation(self, conversation_id: str, title: str = None) -> Optional[Conversation]:
        conv = await self.get_conversation(conversation_id)
        if not conv:
            return None
        if title:
            conv.title = title
        await self.db.commit()
        await self.db.refresh(conv)
        return conv

    async def add_message(self, conversation_id: str, role: str, content: str,
                           model: str = None, tokens_input: int = None, tokens_output: int = None,
                           cost: float = None, agent_step: str = None) -> Message:
        msg = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            model=model,
            tokens_input=tokens_input,
            tokens_output=tokens_output,
            cost=cost,
            agent_step=agent_step,
        )
        self.db.add(msg)
        # 自动生成标题：用第一条用户消息
        if role == "user":
            conv = await self.get_conversation(conversation_id)
            if conv and conv.title == "新对话":
                conv.title = re.sub(r'[^\w\s一-鿿]', '', content)[:50]
        await self.db.commit()
        await self.db.refresh(msg)
        return msg

    async def get_messages(self, conversation_id: str, limit: int = 100) -> List[Message]:
        result = await self.db.execute(
            select(Message).where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at).limit(limit)
        )
        return list(result.scalars().all())
