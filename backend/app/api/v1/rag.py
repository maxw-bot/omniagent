"""RAG API 端点 — 文档摄入、语义搜索、RAG 问答。"""
import os
import json
import tempfile
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db, client_factory, get_rag_engine, require_auth
from app.models.database import RAGDocument
from app.models.schemas import RAGSearchRequest, RAGQueryRequest
from app.core.router import ModelRouter
from app.services.conversation_service import ConversationService
from app.services.chat_service import ChatService

router = APIRouter(prefix="/rag", tags=["rag"])


@router.post("/ingest")
async def ingest_file(file: UploadFile = File(...), db: AsyncSession = Depends(get_db),
                      _=Depends(require_auth)):
    allowed = {".pdf", ".txt", ".md"}
    ext = Path(file.filename).suffix.lower()
    if ext not in allowed:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式: {ext}，仅支持 PDF/TXT/MD")

    content = await file.read()
    file_size = len(content)
    tmp_path = f"/tmp/{uuid.uuid4().hex}{ext}" if os.name != "nt" else f"C:/Windows/Temp/{uuid.uuid4().hex}{ext}"

    with open(tmp_path, "wb") as f:
        f.write(content)

    rag = get_rag_engine()
    try:
        chunks = await rag.ingest_file_async(tmp_path)
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

    doc = RAGDocument(filename=file.filename, file_type=ext[1:], file_size=file_size, chunks_count=chunks)
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    return {
        "document_id": doc.id,
        "filename": doc.filename,
        "file_type": doc.file_type,
        "file_size_bytes": file_size,
        "chunks_indexed": chunks,
        "stats": rag.stats(),
    }


@router.post("/search")
async def search_documents(req: RAGSearchRequest, _=Depends(require_auth)):
    rag = get_rag_engine()
    results = await rag.search_async(req.query, req.top_k)
    return {"results": results}


@router.post("/query")
async def rag_query(req: RAGQueryRequest, db: AsyncSession = Depends(get_db),
                    _=Depends(require_auth)):
    rag = get_rag_engine()
    # 先用 RAG 搜索上下文
    results = await rag.search_async(req.question, req.top_k)

    if req.model == "auto":
        routed = ModelRouter.route(req.question)
    else:
        routed = req.model

    client = client_factory.get_async_client(routed)
    if not client:
        available = client_factory.available_models()
        if not available:
            raise HTTPException(status_code=503, detail="没有可用的模型")
        client = client_factory.get_async_client(available[0])
        routed = available[0]

    model_name = client_factory.get_model_name(routed)

    # 构建 RAG 提示词
    context = "\n\n---\n\n".join(
        [f"[来源 {i+1}] (相关度: {r['score']})\n{r['content']}"
         for i, r in enumerate(results) if r['score'] > 0]
    )
    messages = [
        {"role": "system", "content": f"请基于以下参考材料回答问题。如果材料中没有相关信息，请如实说明。\n\n【参考材料】\n{context}"},
        {"role": "user", "content": req.question},
    ]

    if req.stream:
        async def event_stream():
            yield f"event: message_start\ndata: {json.dumps({'results_count': len(results)}, ensure_ascii=False)}\n\n"
            full_content = ""
            try:
                response = await client.chat.completions.create(
                    model=model_name, messages=messages, temperature=0.3, max_tokens=1024, stream=True
                )
                async for chunk in response:
                    delta = chunk.choices[0].delta
                    if delta.content:
                        token = delta.content
                        full_content += token
                        yield f"event: delta\ndata: {json.dumps({'content': token}, ensure_ascii=False)}\n\n"
                yield f"event: message_stop\ndata: {json.dumps({'content': full_content, 'model_used': model_name}, ensure_ascii=False)}\n\n"
            except Exception as e:
                yield f"event: error\ndata: {json.dumps({'message': str(e)}, ensure_ascii=False)}\n\n"

        return StreamingResponse(event_stream(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "Connection": "keep-alive"})
    else:
        response = await client.chat.completions.create(
            model=model_name, messages=messages, temperature=0.3, max_tokens=1024
        )
        return {
            "content": response.choices[0].message.content or "",
            "model_used": model_name,
            "sources": [{"content": r["content"][:200], "score": r["score"]} for r in results if r["score"] > 0],
        }


@router.get("/stats")
async def rag_stats(db: AsyncSession = Depends(get_db), _=Depends(require_auth)):
    from sqlalchemy import func
    rag = get_rag_engine()
    stats = rag.stats()
    result = await db.execute(func.count(RAGDocument.id))
    total_docs = result.scalar()
    return {**stats, "total_documents": total_docs}


@router.delete("/documents/{document_id}", status_code=204)
async def delete_document(document_id: str, db: AsyncSession = Depends(get_db),
                          _=Depends(require_auth)):
    from sqlalchemy import select
    result = await db.execute(select(RAGDocument).where(RAGDocument.id == document_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    if doc.chroma_ids:
        import json as _json
        try:
            chroma_ids = _json.loads(doc.chroma_ids)
            rag = get_rag_engine()
            await rag.delete_by_chroma_ids(chroma_ids)
        except Exception:
            pass
    await db.delete(doc)
    await db.commit()
