"""FastAPI 依赖注入。"""
import os
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.config import DATABASE_URL, AUTH_API_KEY
from app.core.client_factory import ClientFactory
from app.core.rag_engine import RAGEngine
from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, expire_on_commit=False)

client_factory = ClientFactory()

# 懒加载 RAG engine
_rag_engine = None

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def get_rag_engine() -> RAGEngine:
    global _rag_engine
    if _rag_engine is None:
        openai_key = os.getenv("OPENAI_API_KEY", "")
        _rag_engine = RAGEngine(persist_dir="./chroma_db", openai_api_key=openai_key)
    return _rag_engine


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        yield session


async def require_auth(api_key: str = Security(api_key_header)):
    if not AUTH_API_KEY:
        return
    if api_key != AUTH_API_KEY:
        raise HTTPException(status_code=403, detail="无效的 API Key")
