"""系统 API 端点 — 模型列表、路由推荐、健康检查。"""
from fastapi import APIRouter, Depends
from app.api.deps import client_factory, get_rag_engine, require_auth
from app.models.schemas import RouteRequest
from app.core.router import ModelRouter

router = APIRouter(prefix="/system", tags=["system"])


@router.get("/models")
async def list_models(_=Depends(require_auth)):
    return {"models": client_factory.all_models_status()}


@router.post("/route")
async def route_task(req: RouteRequest, _=Depends(require_auth)):
    scores = ModelRouter.get_scores(req.task, req.complexity)
    recommended = max(scores, key=scores.get)
    if scores[recommended] == 0:
        recommended = "deepseek"
    comparison = ModelRouter.compare_cost(req.task, 500, 500)
    return {
        "recommended_model": recommended,
        "model_scores": scores,
        "cost_comparison": comparison,
    }


@router.get("/health")
async def health():
    rag = get_rag_engine()
    return {
        "status": "ok",
        "available_models": client_factory.available_models(),
        "rag_available": rag.vectorstore is not None,
        "db_connected": True,
    }
