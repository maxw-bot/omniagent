'use client';

import { useState, useCallback } from 'react';
import { StreamingText } from '@/components/chat/StreamingText';
import { Button } from '@/components/ui/button';
import { Copy, Check } from 'lucide-react';
import type { TokenUsage } from '@/lib/types';

interface MessageBubbleProps {
  role: 'user' | 'assistant' | 'system';
  content: string;
  model?: string | null;
  tokens?: TokenUsage | null;
  cost?: number | null;
  isStreaming?: boolean;
  created_at?: string | null;
}

function formatCost(cost: number): string {
  return `$${cost.toFixed(6)}`;
}

function formatTokens(tokens: TokenUsage): string {
  return `${tokens.input + tokens.output} tokens`;
}

function formatTime(isoString?: string | null): string {
  if (!isoString) return '';
  try {
    const date = new Date(isoString);
    return date.toLocaleTimeString(undefined, {
      hour: '2-digit',
      minute: '2-digit',
    });
  } catch {
    return '';
  }
}

export function MessageBubble({
  role,
  content,
  model,
  tokens,
  cost,
  isStreaming,
  created_at,
}: MessageBubbleProps) {
  const [copied, setCopied] = useState(false);

  const handleCopy = useCallback(async () => {
    try {
      await navigator.clipboard.writeText(content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Clipboard write failed — silently ignore
    }
  }, [content]);

  const isUser = role === 'user';
  const isAssistant = role === 'assistant';
  const timestamp = formatTime(created_at);

  return (
    <div className={`flex w-full ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`group relative flex max-w-[80%] flex-col gap-1 rounded-xl px-4 py-3 ${
          isUser
            ? 'bg-primary text-primary-foreground'
            : 'bg-muted text-foreground'
        }`}
      >
        {/* Header row */}
        <div className="flex items-center gap-2 text-xs opacity-70">
          <span className="font-medium">{isUser ? 'User' : 'Assistant'}</span>
          {isAssistant && model && (
            <span className="rounded-full bg-background/30 px-2 py-0.5 text-xs">
              {model}
            </span>
          )}
          {timestamp && <span className="ml-auto">{timestamp}</span>}
        </div>

        {/* Content */}
        <div className="min-w-0">
          {isAssistant ? (
            <StreamingText content={content} isStreaming={isStreaming} />
          ) : (
            <div className="whitespace-pre-wrap break-words">{content}</div>
          )}
        </div>

        {/* Footer: tokens, cost */}
        {(tokens || cost !== undefined) && (
          <div className="mt-1 flex items-center gap-3 text-xs opacity-60">
            {tokens && <span>{formatTokens(tokens)}</span>}
            {cost !== undefined && cost !== null && <span>{formatCost(cost)}</span>}
          </div>
        )}

        {/* Copy button — visible only on hover */}
        <Button
          variant="ghost"
          size="icon"
          className="absolute -top-1 -right-1 opacity-0 transition-opacity group-hover:opacity-100"
          onClick={handleCopy}
          aria-label="Copy message"
        >
          {copied ? (
            <Check className="h-3 w-3 text-green-500" />
          ) : (
            <Copy className="h-3 w-3" />
          )}
        </Button>
      </div>
    </div>
  );
}
