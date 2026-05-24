'use client';

import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useChatStore } from '@/lib/stores/chat-store';
import { ConversationList } from '@/components/layout/ConversationList';
import { Button } from '@/components/ui/button';
import { MessageSquare, Bot, Database, Settings, Plus } from 'lucide-react';

const NAV_ITEMS = [
  { href: '/chat', label: 'Chat', icon: MessageSquare },
  { href: '/agents', label: 'Agents', icon: Bot },
  { href: '/rag', label: 'RAG', icon: Database },
  { href: '/settings', label: 'Settings', icon: Settings },
];

interface SidebarProps {
  onSelect?: () => void;
}

export function Sidebar({ onSelect }: SidebarProps) {
  const router = useRouter();
  const activeConversationId = useChatStore((s) => s.activeConversationId);
  const removeConversation = useChatStore((s) => s.removeConversation);
  const resetChat = useChatStore((s) => s.resetChat);

  const handleSelect = (id: string) => {
    router.push(`/chat/${id}`);
    onSelect?.();
  };

  const handleDelete = (id: string) => {
    removeConversation(id);
  };

  const handleNewConversation = () => {
    resetChat();
    router.push('/chat/new');
    onSelect?.();
  };

  return (
    <div className="flex h-full flex-col bg-sidebar text-sidebar-foreground">
      <div className="flex items-center justify-between border-b border-sidebar-border px-4 py-3">
        <h1 className="text-lg font-bold tracking-tight">OmniAgent</h1>
        <Button variant="ghost" size="icon" onClick={handleNewConversation} aria-label="新对话">
          <Plus className="h-4 w-4" />
        </Button>
      </div>

      <nav className="flex flex-col gap-1 border-b border-sidebar-border px-2 py-3">
        {NAV_ITEMS.map((item) => (
          <Link
            key={item.href}
            href={item.href}
            onClick={onSelect}
            className="flex items-center gap-3 rounded-lg px-2.5 py-1.5 text-sm font-medium transition-colors hover:bg-muted hover:text-foreground"
          >
            <item.icon className="h-4 w-4" />
            <span>{item.label}</span>
          </Link>
        ))}
      </nav>

      <div className="min-h-0 flex-1">
        <ConversationList
          onSelect={handleSelect}
          onDelete={handleDelete}
          activeId={activeConversationId ?? null}
        />
      </div>
    </div>
  );
}
