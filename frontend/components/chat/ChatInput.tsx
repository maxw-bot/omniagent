'use client';

import { useRef, useCallback, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Switch } from '@/components/ui/switch';
import { Send, Square, Database } from 'lucide-react';

interface ChatInputProps {
  onSend: (text: string) => void;
  onStop: () => void;
  isStreaming: boolean;
  ragEnabled: boolean;
  onRagToggle: () => void;
}

export function ChatInput({ onSend, onStop, isStreaming, ragEnabled, onRagToggle }: ChatInputProps) {
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const autoResize = useCallback(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.min(el.scrollHeight, 144)}px`;
  }, []);

  useEffect(() => { autoResize(); }, [autoResize]);
  useEffect(() => { textareaRef.current?.focus(); }, []);

  const handleSend = useCallback(() => {
    const text = textareaRef.current?.value.trim();
    if (!text || isStreaming) return;
    onSend(text);
    if (textareaRef.current) {
      textareaRef.current.value = '';
      textareaRef.current.style.height = 'auto';
    }
  }, [onSend, isStreaming]);

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        handleSend();
      }
    },
    [handleSend],
  );

  return (
    <div className="border-t bg-background px-4 py-3">
      <div className="flex items-end gap-2">
        <div className="flex shrink-0 items-center gap-1.5 pb-1">
          <Switch checked={ragEnabled} onCheckedChange={onRagToggle} disabled={isStreaming} aria-label="RAG" />
          <Database className="h-4 w-4 text-muted-foreground" />
        </div>

        <Textarea
          ref={textareaRef}
          onKeyDown={handleKeyDown}
          onInput={autoResize}
          placeholder="输入消息... (Enter 发送, Shift+Enter 换行)"
          disabled={isStreaming}
          rows={1}
          className="min-h-[40px] max-h-[144px] flex-1 resize-none"
        />

        {isStreaming ? (
          <Button variant="destructive" size="icon" onClick={onStop} className="shrink-0" aria-label="停止">
            <Square className="h-4 w-4" />
          </Button>
        ) : (
          <Button variant="default" size="icon" onClick={handleSend} className="shrink-0" aria-label="发送">
            <Send className="h-4 w-4" />
          </Button>
        )}
      </div>
    </div>
  );
}
