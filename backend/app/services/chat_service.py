"""聊天编排服务 — 模型路由 + 消息历史 + 流式生成。"""
from typing import AsyncGenerator, Optional
from openai import AsyncOpenAI
from app.core.router import ModelRouter
from app.core.rag_engine import RAGEngine
from app.services.conversation_service import ConversationService
from app.config import MODELS


class ChatService:

    def __init__(self, conv_service: ConversationService, client_factory, rag_engine: Optional[RAGEngine] = None):
        self.conv = conv_service
        self.client_factory = client_factory
        self.rag = rag_engine

    async def stream_chat(self, message: str, model: str = "auto", mode: str = "chat",
                          conversation_id: str = None, rag_enabled: bool = False,
                          temperature: float = 0.7, max_tokens: int = 2048) -> AsyncGenerator:
        """流式聊天主流程，yield SSE (event, data) 元组。"""
        # 1. 路由模型
        if model == "auto":
            routed = ModelRouter.route(message)
        else:
            routed = model

        client = self.client_factory.get_async_client(routed)
        if not client:
            available = self.client_factory.available_models()
            if available:
                client = self.client_factory.get_async_client(available[0])
                routed = available[0]
            else:
                yield ("error", {"message": "没有可用的模型"})
                return

        model_name = self.client_factory.get_model_name(routed)

        # 2. 获取或创建对话
        conv = await self.conv.get_or_create(conversation_id, mode)
        await self.conv.add_message(conv.id, "user", message)

        # 3. 构建历史消息
        history = await self.conv.get_messages(conv.id)
        messages = [{"role": m.role, "content": m.content} for m in history[-30:]]

        # 4. RAG 上下文注入
        if rag_enabled and self.rag:
            rag_results = await self.rag.search_async(message, top_k=3)
            rag_context = "\n\n---\n\n".join(
                [f"[参考 {i+1}] {r['content']}" for i, r in enumerate(rag_results) if r['score'] > 0]
            )
            if rag_context:
                messages.insert(0, {
                    "role": "system",
                    "content": f"以下是相关参考材料，请基于这些材料回答问题：\n\n{rag_context}"
                })

        # 5. 流式调用 LLM
        yield ("message_start", {"conversation_id": conv.id})

        full_content = ""
        try:
            response = await client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
            )
            async for chunk in response:
                delta = chunk.choices[0].delta
                if delta.content:
                    token = delta.content
                    full_content += token
                    yield ("delta", {"content": token})

            # 计算成本
            estimated_input = sum(len(m["content"]) for m in messages) // 4
            estimated_output = len(full_content) // 4
            cost = ModelRouter.get_cost_estimate(routed, estimated_input, estimated_output)

            # 保存助手消息
            await self.conv.add_message(
                conv.id, "assistant", full_content,
                model=model_name, tokens_input=estimated_input,
                tokens_output=estimated_output, cost=cost
            )

            yield ("message_stop", {
                "conversation_id": conv.id,
                "model_used": model_name,
                "tokens": {"input": estimated_input, "output": estimated_output},
                "cost": cost,
                "finish_reason": "stop"
            })

        except Exception as e:
            yield ("error", {"message": str(e)})
