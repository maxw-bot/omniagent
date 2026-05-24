'use client';

import { useEffect } from 'react';
import { ModelSelector } from '@/components/chat/ModelSelector';
import { ChatMessages } from '@/components/chat/ChatMessages';
import { ChatInput } from '@/components/chat/ChatInput';
import { useChat } from '@/lib/hooks/useChat';
import { getConversation } from '@/lib/api/chat';

interface ChatContainerProps {
  conversationId?: string;
}

export function ChatContainer({ conversationId }: ChatContainerProps) {
  const {
    messages,
    streamingContent,
    isStreaming,
    sendMessage,
    stopStreaming,
    ragEnabled,
    setRagEnabled,
    setActiveConversation,
  } = useChat();

  useEffect(() => {
    if (conversationId && conversationId !== 'new') {
      getConversation(conversationId).then((data) => {
        setActiveConversation(data.id, data.messages);
      }).catch(() => {});
    }
  }, [conversationId]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className="flex h-full flex-col">
      <header className="flex items-center justify-between border-b bg-background px-4 py-2">
        <h1 className="text-sm font-semibold">Chat</h1>
        <ModelSelector />
      </header>

      <ChatMessages
        messages={messages}
        streamingContent={streamingContent}
        isStreaming={isStreaming}
      />

      <ChatInput
        onSend={sendMessage}
        onStop={stopStreaming}
        isStreaming={isStreaming}
        ragEnabled={ragEnabled}
        onRagToggle={() => setRagEnabled(!ragEnabled)}
      />
    </div>
  );
}
