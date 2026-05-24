'use client';

import { useEffect, useRef, useState, useCallback } from 'react';
import { MessageBubble } from '@/components/chat/MessageBubble';
import { Skeleton } from '@/components/ui/skeleton';
import { Button } from '@/components/ui/button';
import { ArrowDown } from 'lucide-react';
import type { MessageData } from '@/lib/types';

interface ChatMessagesProps {
  messages: MessageData[];
  streamingContent: string;
  isStreaming: boolean;
  isLoading?: boolean;
  onSendSuggestion?: (text: string) => void;
}

const SUGGESTIONS = [
  '写一个Python快速排序',
  '分析量子计算对密码学的影响',
  '小米MIMO是什么',
  '解释一下Transformer架构',
  '用Rust写一个HTTP服务器',
];

function SkeletonMessage({ isUser }: { isUser: boolean }) {
  return (
    <div
      className={`flex w-full ${isUser ? 'justify-end' : 'justify-start'}`}
    >
      <div
        className={`max-w-[80%] rounded-xl px-4 py-3 ${
          isUser ? 'bg-primary/20' : 'bg-muted'
        }`}
      >
        <Skeleton className="mb-2 h-3 w-16" />
        <Skeleton className="mb-1 h-3 w-full" />
        <Skeleton className="h-3 w-3/4" />
      </div>
    </div>
  );
}

export function ChatMessages({
  messages,
  streamingContent,
  isStreaming,
  isLoading,
  onSendSuggestion,
}: ChatMessagesProps) {
  const scrollContainerRef = useRef<HTMLDivElement>(null);
  const bottomRef = useRef<HTMLDivElement>(null);
  const [showScrollButton, setShowScrollButton] = useState(false);
  const isAtBottomRef = useRef(true);

  const scrollToBottom = useCallback((smooth = true) => {
    bottomRef.current?.scrollIntoView({ behavior: smooth ? 'smooth' : 'auto' });
  }, []);

  // Auto-scroll when messages or streaming content updates
  useEffect(() => {
    if (isAtBottomRef.current) {
      scrollToBottom(false);
    }
  }, [messages, streamingContent, scrollToBottom]);

  const handleScroll = useCallback(() => {
    const container = scrollContainerRef.current;
    if (!container) return;
    const { scrollTop, scrollHeight, clientHeight } = container;
    const atBottom = scrollHeight - scrollTop - clientHeight < 80;
    isAtBottomRef.current = atBottom;
    setShowScrollButton(!atBottom);
  }, []);

  // Loading state
  if (isLoading) {
    return (
      <div className="flex flex-1 flex-col gap-4 overflow-hidden p-4">
        <SkeletonMessage isUser />
        <SkeletonMessage isUser={false} />
        <SkeletonMessage isUser />
      </div>
    );
  }

  // Empty state
  if (messages.length === 0 && !isStreaming) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center px-4 py-12">
        <div className="mb-8 text-center">
          <h2 className="mb-2 text-2xl font-semibold text-foreground">
            开始对话
          </h2>
          <p className="text-muted-foreground">
            选择一个话题开始与 AI 对话
          </p>
        </div>
        <div className="grid w-full max-w-md gap-2">
          {SUGGESTIONS.map((suggestion) => (
            <Button
              key={suggestion}
              variant="outline"
              className="h-auto w-full justify-start px-4 py-3 text-left"
              onClick={() => onSendSuggestion?.(suggestion)}
            >
              {suggestion}
            </Button>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="relative flex flex-1 flex-col overflow-hidden">
      <div
        ref={scrollContainerRef}
        onScroll={handleScroll}
        className="flex-1 overflow-y-auto"
      >
        <div className="flex flex-col gap-4 p-4">
          {messages.map((message) => (
            <MessageBubble
              key={message.id}
              role={message.role}
              content={message.content}
              model={message.model}
              tokens={message.tokens}
              cost={message.cost}
              created_at={message.created_at}
            />
          ))}

          {/* Streaming message */}
          {isStreaming && streamingContent && (
            <MessageBubble
              role="assistant"
              content={streamingContent}
              isStreaming
            />
          )}

          <div ref={bottomRef} />
        </div>
      </div>

      {/* Scroll-to-bottom button */}
      {showScrollButton && (
        <Button
          variant="outline"
          size="icon"
          className="absolute bottom-4 right-4 z-10 rounded-full shadow-md"
          onClick={() => scrollToBottom(true)}
          aria-label="Scroll to bottom"
        >
          <ArrowDown className="h-4 w-4" />
        </Button>
      )}
    </div>
  );
}
