'use client';

import { useEffect } from 'react';
import { useChatStore } from '@/lib/stores/chat-store';
import { useChat } from '@/lib/hooks/useChat';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Button } from '@/components/ui/button';
import { Trash2 } from 'lucide-react';

interface ConversationListProps {
  onSelect: (id: string) => void;
  onDelete: (id: string) => void;
  activeId: string | null;
}

function formatDate(isoString?: string): string {
  if (!isoString) return '';
  try {
    const date = new Date(isoString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));
    if (diffDays === 0) return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' });
    if (diffDays === 1) return '昨天';
    if (diffDays < 7) return ['周日', '周一', '周二', '周三', '周四', '周五', '周六'][date.getDay()];
    return `${date.getMonth() + 1}/${date.getDate()}`;
  } catch {
    return '';
  }
}

export function ConversationList({ onSelect, onDelete, activeId }: ConversationListProps) {
  const conversations = useChatStore((s) => s.conversations);
  const { loadConversations } = useChat();

  useEffect(() => {
    loadConversations();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  if (conversations.length === 0) {
    return (
      <div className="flex items-center justify-center p-6 text-sm text-muted-foreground">
        暂无对话
      </div>
    );
  }

  return (
    <ScrollArea className="h-full">
      <div className="flex flex-col gap-1 p-2">
        {conversations.map((conv) => {
          const isActive = conv.id === activeId;
          return (
            <div
              key={conv.id}
              className={`group relative flex cursor-pointer flex-col gap-0.5 rounded-lg px-3 py-2 transition-colors ${
                isActive ? 'bg-accent text-accent-foreground' : 'hover:bg-muted/50'
              }`}
              onClick={() => onSelect(conv.id)}
              role="button"
              tabIndex={0}
              onKeyDown={(e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                  e.preventDefault();
                  onSelect(conv.id);
                }
              }}
            >
              <div className="flex items-center gap-2">
                <span className="truncate text-sm font-medium">{conv.title}</span>
                <span className="ml-auto shrink-0 text-xs text-muted-foreground">
                  {formatDate(conv.updated_at || conv.created_at)}
                </span>
              </div>
              {conv.last_message_preview && (
                <p className="truncate text-xs text-muted-foreground">
                  {conv.last_message_preview.substring(0, 50)}
                </p>
              )}
              <Button
                variant="ghost"
                size="icon"
                className="absolute right-1 top-1/2 -translate-y-1/2 h-6 w-6 opacity-0 transition-opacity group-hover:opacity-100"
                onClick={(e) => {
                  e.stopPropagation();
                  onDelete(conv.id);
                }}
                aria-label="删除对话"
              >
                <Trash2 className="h-3 w-3 text-muted-foreground hover:text-destructive" />
              </Button>
            </div>
          );
        })}
      </div>
    </ScrollArea>
  );
}
