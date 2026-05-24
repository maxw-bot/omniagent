"""RAG 知识增强检索模块 — 文档摄入、向量存储、语义搜索。"""

import os
import hashlib
from typing import Dict, List, Optional
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain.schema import Document


class RAGEngine:
    """基于 ChromaDB 的 RAG 引擎，支持文档摄入与语义检索。"""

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
        """加载已有向量库或新建。"""
        if os.path.exists(self.persist_dir) and os.listdir(self.persist_dir):
            self.vectorstore = Chroma(
                persist_directory=self.persist_dir,
                embedding_function=self.embeddings,
            )

    def ingest_file(self, file_path: str) -> int:
        """摄入单个文件（支持 PDF、TXT、MD）。"""
        if file_path.endswith(".pdf"):
            loader = PyPDFLoader(file_path)
        elif file_path.endswith((".txt", ".md")):
            loader = TextLoader(file_path, encoding="utf-8")
        else:
            raise ValueError(f"不支持的文件格式: {file_path}")

        documents = loader.load()
        return self._index_documents(documents)

    def ingest_text(self, text: str, metadata: Optional[dict] = None) -> int:
        """摄入纯文本。"""
        doc = Document(page_content=text, metadata=metadata or {})
        return self._index_documents([doc])

    def _index_documents(self, documents: list) -> int:
        """切分文档并写入向量库。"""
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

        # ChromaDB 自动持久化
        return len(chunks)

    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """语义搜索，返回 top_k 个相关文档片段。"""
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

    def query(self, question: str, llm_client=None, top_k: int = 5) -> str:
        """基于检索结果回答问题（需要 LLM 客户端）。"""
        search_results = self.search(question, top_k)
        context = "\n\n---\n\n".join(
            [f"[来源 {i+1}] (相关度: {r['score']})\n{r['content']}"
             for i, r in enumerate(search_results)]
        )

        if llm_client is None:
            return f"检索到的相关内容：\n\n{context}"

        prompt = f"""请基于以下参考材料回答问题。如果材料中没有相关信息，请如实说明。

【参考材料】
{context}

【问题】
{question}

【要求】
- 基于材料回答，不要编造
- 引用材料中的具体内容
- 如果信息不足，明确指出
"""
        response = llm_client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=1024,
        )
        return response.choices[0].message.content or ""

    def stats(self) -> dict:
        """获取知识库统计信息。"""
        if self.vectorstore is None:
            return {"total_chunks": 0, "persist_dir": self.persist_dir}
        collection = self.vectorstore._collection
        return {
            "total_chunks": collection.count(),
            "persist_dir": self.persist_dir,
        }
