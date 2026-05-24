"""Pydantic 请求/响应模型。"""
from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


# ── Chat ──
class ChatSendRequest(BaseModel):
    conversation_id: Optional[str] = None
    message: str = Field(..., min_length=1, max_length=32000)
    model: str = Field(default="auto", description="auto | deepseek | gpt4o | claude | qwen")
    mode: str = Field(default="chat", description="chat | research | code")
    rag_enabled: bool = False
    temperature: float = Field(default=0.7, ge=0, le=2.0)
    max_tokens: int = Field(default=2048, ge=1, le=8192)
    stream: bool = True


class ChatSendResponse(BaseModel):
    conversation_id: str
    message_id: str
    role: str = "assistant"
    content: str
    model_used: Optional[str] = None
    tokens: Optional[dict] = None
    cost: Optional[float] = None
    created_at: Optional[str] = None


class ConversationItem(BaseModel):
    id: str
    title: str
    mode: str
    last_message_preview: Optional[str] = None
    message_count: int = 0
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class ConversationListResponse(BaseModel):
    conversations: List[ConversationItem]
    total: int


class ConversationDetailResponse(BaseModel):
    id: str
    title: str
    mode: str
    messages: List[dict]
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class ConversationUpdateRequest(BaseModel):
    title: Optional[str] = None


# ── Agents ──
class ResearchPipelineRequest(BaseModel):
    conversation_id: Optional[str] = None
    topic: str = Field(..., min_length=1, max_length=5000)
    depth: str = Field(default="medium", description="low | medium | high")
    writing_style: str = Field(default="专业")
    model: str = Field(default="auto")
    stream: bool = True


class CodePipelineRequest(BaseModel):
    conversation_id: Optional[str] = None
    requirement: str = Field(..., min_length=1, max_length=10000)
    language: str = Field(default="python")
    model: str = Field(default="auto")
    stream: bool = True


class AgentInfo(BaseModel):
    id: str
    name: str
    description: str
    available: bool


class PipelineInfo(BaseModel):
    id: str
    name: str
    steps: List[str]
    description: str


class AgentsAvailableResponse(BaseModel):
    agents: List[AgentInfo]
    pipelines: List[PipelineInfo]


# ── RAG ──
class RAGSearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)


class RAGQueryRequest(BaseModel):
    question: str = Field(..., min_length=1)
    model: str = Field(default="auto")
    top_k: int = Field(default=5, ge=1, le=20)
    stream: bool = True


class RAGSearchResult(BaseModel):
    content: str
    score: float
    metadata: dict = {}


class RAGSearchResponse(BaseModel):
    results: List[RAGSearchResult]


class RAGIngestResponse(BaseModel):
    document_id: str
    filename: str
    file_type: str
    file_size_bytes: int
    chunks_indexed: int
    stats: dict


class RAGStatsResponse(BaseModel):
    total_chunks: int
    total_documents: int = 0
    persist_dir: str


# ── System ──
class ModelInfo(BaseModel):
    key: str
    name: str
    provider: str
    available: bool
    cost_per_1k_input: float
    cost_per_1k_output: float
    strengths: List[str]
    max_tokens: int


class ModelsResponse(BaseModel):
    models: List[ModelInfo]


class RouteRequest(BaseModel):
    task: str = Field(..., min_length=1)
    complexity: str = Field(default="medium", description="low | medium | high")


class RouteResponse(BaseModel):
    recommended_model: str
    model_scores: Dict[str, int]
    cost_comparison: dict


class HealthResponse(BaseModel):
    status: str = "ok"
    available_models: List[str]
    rag_available: bool
    db_connected: bool
