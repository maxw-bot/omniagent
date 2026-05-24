"""Agent 流水线 API。"""
import json
from openai import AsyncOpenAI
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db, client_factory, require_auth
from app.models.schemas import ResearchPipelineRequest, CodePipelineRequest
from app.services.conversation_service import ConversationService
from app.core.agents import AgentOrchestrator
from app.core.router import ModelRouter

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("/available")
async def get_available(_=Depends(require_auth)):
    return {
        "agents": [
            {"id": "research", "name": "ResearchAgent", "description": "信息检索与知识整合专家", "available": True},
            {"id": "writing", "name": "WritingAgent", "description": "专业内容创作者", "available": True},
            {"id": "review", "name": "ReviewAgent", "description": "严格的内容质量审核专家", "available": True},
            {"id": "code_generator", "name": "CodeAgent (Generator)", "description": "代码生成", "available": True},
            {"id": "code_reviewer", "name": "CodeAgent (Reviewer)", "description": "代码审查与分析", "available": True},
        ],
        "pipelines": [
            {"id": "research", "name": "Research Pipeline", "steps": ["research", "writing", "review"],
             "description": "Research -> Write -> Review"},
            {"id": "code", "name": "Code Pipeline", "steps": ["code_gen", "code_review"],
             "description": "Code Gen -> Code Review"},
        ]
    }


@router.post("/pipeline/research")
async def run_research_pipeline(req: ResearchPipelineRequest,
                                 db: AsyncSession = Depends(get_db),
                                 _=Depends(require_auth)):
    if req.model == "auto":
        routed = ModelRouter.route(req.topic, complexity=req.depth)
    else:
        routed = req.model

    client = client_factory.get_async_client(routed)
    if not client:
        available = client_factory.available_models()
        if not available:
            return StreamingResponse(iter(["event: error\ndata: {\"message\":\"没有可用的模型\"}\n\n"]),
                                     media_type="text/event-stream")
        client = client_factory.get_async_client(available[0])
        routed = available[0]

    orchestrator = AgentOrchestrator(model=client_factory.get_model_name(routed))
    conv_service = ConversationService(db)
    conv = await conv_service.get_or_create(req.conversation_id, mode="research")
    await conv_service.add_message(conv.id, "user", f"研究主题：{req.topic}")
    await conv_service.add_message(conv.id, "system", f"流水线：Research → Write → Review | 模型：{routed}")

    async def event_stream():
        events = []

        async def collect(event_type, data):
            events.append((event_type, data))

        await orchestrator.run_research_pipeline(
            client, req.topic, req.depth, req.writing_style, stream_callback=collect
        )

        for event_type, data in events:
            payload = json.dumps(data, ensure_ascii=False)
            yield f"event: {event_type}\ndata: {payload}\n\n"

        yield f"event: pipeline_complete\ndata: {json.dumps({'conversation_id': conv.id, 'total_steps': 3}, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
    )


@router.post("/pipeline/code")
async def run_code_pipeline(req: CodePipelineRequest,
                             db: AsyncSession = Depends(get_db),
                             _=Depends(require_auth)):
    if req.model == "auto":
        routed = ModelRouter.route(req.requirement)
    else:
        routed = req.model

    client = client_factory.get_async_client(routed)
    if not client:
        available = client_factory.available_models()
        if not available:
            return StreamingResponse(iter(["event: error\ndata: {\"message\":\"没有可用的模型\"}\n\n"]),
                                     media_type="text/event-stream")
        client = client_factory.get_async_client(available[0])
        routed = available[0]

    orchestrator = AgentOrchestrator(model=client_factory.get_model_name(routed))
    conv_service = ConversationService(db)
    conv = await conv_service.get_or_create(req.conversation_id, mode="code")
    await conv_service.add_message(conv.id, "user", f"代码需求：{req.requirement}")
    await conv_service.add_message(conv.id, "system", f"流水线：Code Gen → Code Review | 模型：{routed}")

    async def event_stream():
        events = []

        async def collect(event_type, data):
            events.append((event_type, data))

        await orchestrator.run_code_pipeline(
            client, req.requirement, req.language, stream_callback=collect
        )

        for event_type, data in events:
            payload = json.dumps(data, ensure_ascii=False)
            yield f"event: {event_type}\ndata: {payload}\n\n"

        yield f"event: pipeline_complete\ndata: {json.dumps({'conversation_id': conv.id, 'total_steps': 2}, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
    )
