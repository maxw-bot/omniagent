import { request, API_BASE } from "./client";

interface ResearchPipelineBody {
  topic: string;
  depth?: string;
  writing_style?: string;
  model?: string;
}

interface CodePipelineBody {
  requirement: string;
  language?: string;
  model?: string;
}

export async function getAvailableAgents(): Promise<{
  agents: Array<{ name: string; description: string; available: boolean }>;
}> {
  return request("/api/v1/agents/available");
}

/**
 * Helper that reads and parses SSE events from a fetch Response stream.
 */
async function parseSSEStream(
  response: Response,
  onEvent: (event: string, data: any) => void
): Promise<void> {
  const reader = response.body?.getReader();
  if (!reader) {
    throw new Error("No response body");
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
}

/**
 * Run the research agent pipeline with SSE streaming.
 * Returns an AbortController to cancel the request.
 */
export async function runResearchPipeline(
  body: ResearchPipelineBody,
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
    const res = await fetch(
      `${API_BASE}/api/v1/agents/pipeline/research`,
      {
        method: "POST",
        headers,
        body: JSON.stringify({ ...body, stream: true }),
        signal: controller.signal,
      }
    );

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      onError(new Error(err.detail || `HTTP ${res.status}`));
      return controller;
    }

    await parseSSEStream(res, onEvent);
  } catch (err: any) {
    if (err.name !== "AbortError") {
      onError(err);
    }
  }

  return controller;
}

/**
 * Run the code generation agent pipeline with SSE streaming.
 * Returns an AbortController to cancel the request.
 */
export async function runCodePipeline(
  body: CodePipelineBody,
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
    const res = await fetch(
      `${API_BASE}/api/v1/agents/pipeline/code`,
      {
        method: "POST",
        headers,
        body: JSON.stringify({ ...body, stream: true }),
        signal: controller.signal,
      }
    );

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      onError(new Error(err.detail || `HTTP ${res.status}`));
      return controller;
    }

    await parseSSEStream(res, onEvent);
  } catch (err: any) {
    if (err.name !== "AbortError") {
      onError(err);
    }
  }

  return controller;
}
