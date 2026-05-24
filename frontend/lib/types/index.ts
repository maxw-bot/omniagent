// ============================================================================
// Core request/response types
// ============================================================================

export interface ChatSendRequest {
  conversation_id?: string;
  message: string;
  model: "auto" | "deepseek" | "gpt4o" | "claude" | "qwen";
  mode: "chat" | "research" | "code";
  rag_enabled: boolean;
  temperature: number;
  max_tokens: number;
  stream: boolean;
}

export const DEFAULT_CHAT_REQUEST: Partial<ChatSendRequest> = {
  model: "auto",
  mode: "chat",
  rag_enabled: false,
  temperature: 0.7,
  max_tokens: 2048,
  stream: true,
};

export interface ConversationItem {
  id: string;
  title: string;
  mode: string;
  last_message_preview?: string;
  message_count: number;
  created_at?: string;
  updated_at?: string;
}

export interface TokenUsage {
  input: number;
  output: number;
}

export interface MessageData {
  id: string;
  role: "user" | "assistant" | "system";
  content: string;
  model?: string;
  tokens?: TokenUsage;
  cost?: number;
  agent_step?: string;
  created_at?: string;
}

export interface ConversationDetailResponse {
  id: string;
  title: string;
  mode: string;
  messages: MessageData[];
  created_at?: string;
  updated_at?: string;
}

export interface ModelInfo {
  key: string;
  name: string;
  provider: string;
  available: boolean;
  cost_per_1k_input: number;
  cost_per_1k_output: number;
  strengths: string[];
  max_tokens: number;
}

// ============================================================================
// SSE Events
// ============================================================================

export interface SSEMessageStart {
  conversation_id: string;
  message_id?: string;
}

export interface SSEDelta {
  content: string;
  step?: string;
}

export interface SSEMessageStop {
  conversation_id: string;
  model_used: string;
  tokens: TokenUsage;
  cost: number;
  finish_reason: string;
}

export interface SSEError {
  message: string;
}

export interface SSEStepStart {
  step: string;
  label: string;
  agent: string;
}

export interface SSEStepComplete {
  step: string;
  content: string;
}

export interface SSEPipelineComplete {
  conversation_id: string;
  steps: string[];
  total_cost?: number;
}

// ============================================================================
// RAG types
// ============================================================================

export interface RAGSearchResult {
  content: string;
  score: number;
  metadata: Record<string, any>;
}

export interface RAGDocument {
  id: string;
  filename: string;
  file_type: string;
  file_size: number;
  chunks_count: number;
  ingested_at: string;
}
