import { request, API_BASE } from "./client";
import type {
  ChatSendRequest,
  ConversationItem,
  ConversationDetailResponse,
} from "@/lib/types";

/**
 * Send a chat message with SSE streaming.
 *
 * Parses Server-Sent Events from the response stream and calls `onEvent`
 * with the event name and parsed data for each received event.
 *
 * Returns an AbortController that can be used to cancel the request.
 */
export async function sendMessageStream(
  body: ChatSendRequest,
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
    const res = await fetch(`${API_BASE}/api/v1/chat/send`, {
      method: "POST",
      headers,
      body: JSON.stringify({ ...body, stream: true }),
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
            const data = JSON.parse(line.slice(6));
            onEvent(currentEvent, data);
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

export async function listConversations(): Promise<{
  conversations: ConversationItem[];
  total: number;
}> {
  return request("/api/v1/chat/conversations");
}

export async function getConversation(
  id: string
): Promise<ConversationDetailResponse> {
  return request(`/api/v1/chat/conversations/${id}`);
}

export async function deleteConversation(id: string): Promise<void> {
  return request(`/api/v1/chat/conversations/${id}`, { method: "DELETE" });
}

export async function updateConversation(
  id: string,
  title: string
): Promise<void> {
  return request(`/api/v1/chat/conversations/${id}`, {
    method: "PATCH",
    body: JSON.stringify({ title }),
  });
}
