import { request, API_BASE } from "./client";
import type { RAGSearchResult } from "@/lib/types";

export interface FileUploadResult {
  document_id: string;
  filename: string;
  file_type: string;
  file_size_bytes: number;
  chunks_indexed: number;
  stats: any;
}

/**
 * Upload a file to the RAG ingestion endpoint.
 */
export async function uploadFile(file: File): Promise<FileUploadResult> {
  const apiKey = sessionStorage.getItem("auth_api_key");
  const formData = new FormData();
  formData.append("file", file);

  const headers: Record<string, string> = {};
  if (apiKey) {
    headers["X-API-Key"] = apiKey;
  }

  const res = await fetch(`${API_BASE}/api/v1/rag/ingest`, {
    method: "POST",
    headers,
    body: formData,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `Upload failed (HTTP ${res.status})`);
  }

  return res.json();
}

/**
 * Search indexed documents via RAG.
 */
export async function searchDocuments(
  query: string,
  topK: number = 5
): Promise<{ results: RAGSearchResult[] }> {
  return request("/api/v1/rag/search", {
    method: "POST",
    body: JSON.stringify({ query, top_k: topK }),
  });
}

/**
 * Send a RAG question with SSE streaming, returning cited results + generated answer.
 * Returns an AbortController to cancel the request.
 */
export async function ragQuery(
  question: string,
  onEvent: (event: string, data: any) => void,
  onError: (error: Error) => void
): Promise<AbortController> {
  const controller = new AbortController();
  const apiKey = sessionStorage.getItem("auth_api_key");
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  if (apiKey) {
    headers["X-API-Key"] = apiKey;
  }

  try {
    const res = await fetch(`${API_BASE}/api/v1/rag/query`, {
      method: "POST",
      headers,
      body: JSON.stringify({ question, stream: true }),
      signal: controller.signal,
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      onError(new Error(err.detail || `HTTP ${res.status}`));
      return controller;
    }

    const reader = res.body?.getReader();
    if (!reader) {
      onError(new Error("No response body"));
      return controller;
    }

    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop() || "";

      let currentEvent = "";
      for (const line of lines) {
        if (line.startsWith("event: ")) {
          currentEvent = line.slice(7).trim();
        } else if (line.startsWith("data: ")) {
          try {
            onEvent(currentEvent, JSON.parse(line.slice(6)));
          } catch {
            // Skip unparseable lines
          }
        }
      }
    }
  } catch (err: any) {
    if (err.name !== "AbortError") {
      onError(err);
    }
  }

  return controller;
}

/**
 * Get RAG index statistics.
 */
export async function getRAGStats(): Promise<{
  total_chunks: number;
  total_documents: number;
  persist_dir: string;
}> {
  return request("/api/v1/rag/stats");
}

/**
 * Delete a document from the RAG index by ID.
 */
export async function deleteRAGDocument(id: string): Promise<void> {
  return request(`/api/v1/rag/documents/${id}`, { method: "DELETE" });
}
