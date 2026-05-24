import { create } from 'zustand';
import type { ConversationItem, MessageData } from '@/lib/types';

interface ChatState {
  conversations: ConversationItem[];
  activeConversationId: string | null;
  messages: MessageData[];
  streamingContent: string;
  isStreaming: boolean;
  selectedModel: string;
  ragEnabled: boolean;

  setActiveConversation: (id: string | null, messages?: MessageData[]) => void;
  addMessage: (msg: MessageData) => void;
  appendStreamContent: (token: string) => void;
  startStreaming: () => void;
  finishStreaming: (assistantMessage: MessageData) => void;
  setConversations: (list: ConversationItem[]) => void;
  removeConversation: (id: string) => void;
  updateConversationTitle: (id: string, title: string) => void;
  setModel: (model: string) => void;
  setRagEnabled: (enabled: boolean) => void;
  resetChat: () => void;
}

export const useChatStore = create<ChatState>()((set) => ({
  conversations: [],
  activeConversationId: null,
  messages: [],
  streamingContent: '',
  isStreaming: false,
  selectedModel: 'auto',
  ragEnabled: false,

  setActiveConversation: (id, messages) =>
    set({ activeConversationId: id, messages: messages ?? [] }),

  addMessage: (msg) =>
    set((state) => ({ messages: [...state.messages, msg] })),

  appendStreamContent: (token) =>
    set((state) => ({ streamingContent: state.streamingContent + token })),

  startStreaming: () =>
    set({ isStreaming: true, streamingContent: '' }),

  finishStreaming: (assistantMessage) =>
    set((state) => ({
      messages: [...state.messages, assistantMessage],
      streamingContent: '',
      isStreaming: false,
    })),

  setConversations: (list) => set({ conversations: list }),

  removeConversation: (id) =>
    set((state) => ({
      conversations: state.conversations.filter((c) => c.id !== id),
      activeConversationId:
        state.activeConversationId === id ? null : state.activeConversationId,
      messages: state.activeConversationId === id ? [] : state.messages,
    })),

  updateConversationTitle: (id, title) =>
    set((state) => ({
      conversations: state.conversations.map((c) =>
        c.id === id ? { ...c, title } : c
      ),
    })),

  setModel: (model) => set({ selectedModel: model }),

  setRagEnabled: (enabled) => set({ ragEnabled: enabled }),

  resetChat: () =>
    set({
      activeConversationId: null,
      messages: [],
      streamingContent: '',
      isStreaming: false,
    }),
}));
