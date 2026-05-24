"""RAG 知识增强检索模块 — 文档摄入、向量存储、语义搜索。"""
import os
import asyncio
import tempfile
from pathlib import Path
from typing import Dict, List, Optional
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain.schema import Document


class RAGEngine:
    """基于 ChromaDB 的 RAG 引擎。"""

    def __init__(self, persist_dir: str = "./chroma_db", openai_api_key: str = "", openai_base_url: str = ""):
        self.persist_dir = persist_dir
        self.embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small",
            api_key=openai_api_key or os.getenv("OPENAI_API_KEY", ""),
            base_url=openai_base_url or "https://api.openai.com/v1",
        )
        self.vectorstore: Optional[Chroma] = None
        self._load_or_create()

    def _load_or_create(self):
        if os.path.exists(self.persist_dir) and os.listdir(self.persist_dir):
            self.vectorstore = Chroma(
                persist_directory=self.persist_dir,
                embedding_function=self.embeddings,
            )

    async def ingest_file_async(self, file_path: str) -> int:
        return await asyncio.to_thread(self.ingest_file, file_path)

    def ingest_file(self, file_path: str) -> int:
        if file_path.endswith(".pdf"):
            loader = PyPDFLoader(file_path)
        elif file_path.endswith((".txt", ".md")):
            loader = TextLoader(file_path, encoding="utf-8")
        else:
            raise ValueError(f"不支持的文件格式: {file_path}")
        documents = loader.load()
        return self._index_documents(documents)

    async def ingest_text_async(self, text: str, metadata: Optional[dict] = None) -> int:
        return await asyncio.to_thread(self.ingest_text, text, metadata)

    def ingest_text(self, text: str, metadata: Optional[dict] = None) -> int:
        doc = Document(page_content=text, metadata=metadata or {})
        return self._index_documents([doc])

    def _index_documents(self, documents: list) -> int:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", "。", ".", " ", ""],
        )
        chunks = splitter.split_documents(documents)

        if self.vectorstore is None:
            self.vectorstore = Chroma.from_documents(
                documents=chunks,
                embedding=self.embeddings,
                persist_directory=self.persist_dir,
            )
        else:
            self.vectorstore.add_documents(chunks)

        return len(chunks)

    async def search_async(self, query: str, top_k: int = 5) -> List[Dict]:
        return await asyncio.to_thread(self.search, query, top_k)

    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        if self.vectorstore is None:
            return [{"content": "知识库为空，请先摄入文档。", "score": 0, "metadata": {}}]

        docs_with_scores = self.vectorstore.similarity_search_with_score(query, k=top_k)
        results = []
        for doc, score in docs_with_scores:
            results.append({
                "content": doc.page_content,
                "score": round(float(score), 4),
                "metadata": doc.metadata,
            })
        return results

    async def delete_by_chroma_ids(self, chroma_ids: list) -> None:
        if self.vectorstore and chroma_ids:
            await asyncio.to_thread(self.vectorstore._collection.delete, ids=chroma_ids)

    def stats(self) -> dict:
        if self.vectorstore is None:
            return {"total_chunks": 0, "persist_dir": self.persist_dir}
        collection = self.vectorstore._collection
        return {
            "total_chunks": collection.count(),
            "persist_dir": self.persist_dir,
        }
