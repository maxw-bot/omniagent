'use client';

import { useRef, useCallback } from 'react';
import { useChatStore } from '@/lib/stores/chat-store';
import { sendMessageStream, listConversations } from '@/lib/api/chat';
import type { MessageData } from '@/lib/types';

function tempId(prefix: string): string {
  return `${prefix}-${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;
}

export function useChat() {
  const controllerRef = useRef<AbortController | null>(null);
  const store = useChatStore();

  const sendMessage = useCallback(
    async (text: string) => {
      controllerRef.current?.abort();

      const userMessage: MessageData = {
        id: tempId('user'),
        role: 'user',
        content: text,
        created_at: new Date().toISOString(),
      };
      store.addMessage(userMessage);
      store.startStreaming();

      const onEvent = (event: string, data: any) => {
        switch (event) {
          case 'message_start':
            if (data.conversation_id) {
              store.setActiveConversation(data.conversation_id);
            }
            break;
          case 'delta':
            if (data.content) {
              store.appendStreamContent(data.content);
            }
            break;
          case 'message_stop': {
            const latest = useChatStore.getState();
            store.finishStreaming({
              id: data.message_id || tempId('assistant'),
              role: 'assistant',
              content: latest.streamingContent,
              model: data.model_used ?? store.selectedModel ?? null,
              tokens: data.tokens ?? null,
              cost: data.cost ?? null,
              created_at: new Date().toISOString(),
            });
            break;
          }
          case 'error':
            alert(data.message || '处理消息时出错');
            store.finishStreaming({
              id: tempId('error'),
              role: 'assistant',
              content: `Error: ${data.message || '请求失败'}`,
              created_at: new Date().toISOString(),
            });
            break;
        }
      };

      const onError = (err: Error) => {
        if (err.name !== 'AbortError') {
          alert(err.message || '发送失败，请检查连接');
          const latest = useChatStore.getState();
          if (latest.streamingContent) {
            store.finishStreaming({
              id: tempId('assistant'),
              role: 'assistant',
              content: latest.streamingContent,
              created_at: new Date().toISOString(),
            });
          } else {
            store.resetChat();
          }
        }
      };

      controllerRef.current = await sendMessageStream(
        {
          message: text,
          conversation_id: store.activeConversationId || undefined,
          model: (store.selectedModel as any) || 'auto',
          mode: 'chat',
          rag_enabled: store.ragEnabled,
          temperature: 0.7,
          max_tokens: 2048,
          stream: true,
        },
        onEvent,
        onError
      );
    },
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [store.activeConversationId, store.selectedModel, store.ragEnabled]
  );

  const stopStreaming = useCallback(() => {
    controllerRef.current?.abort();
  }, []);

  const loadConversations = useCallback(async () => {
    try {
      const data = await listConversations();
      useChatStore.getState().setConversations(data.conversations);
    } catch {}
  }, []);

  return {
    conversations: store.conversations,
    activeConversationId: store.activeConversationId,
    messages: store.messages,
    streamingContent: store.streamingContent,
    isStreaming: store.isStreaming,
    selectedModel: store.selectedModel,
    ragEnabled: store.ragEnabled,
    setActiveConversation: store.setActiveConversation,
    setModel: store.setModel,
    setRagEnabled: store.setRagEnabled,
    removeConversation: store.removeConversation,
    updateConversationTitle: store.updateConversationTitle,
    resetChat: store.resetChat,
    sendMessage,
    stopStreaming,
    loadConversations,
  };
}
