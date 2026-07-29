'use client';

import { useState, useMemo } from 'react';
import { Plus, Search, MessageSquare, PanelLeftClose } from 'lucide-react';
import type { Conversation } from '@/hooks/use-chat';

interface ConversationListProps {
  conversations: Conversation[];
  activeConversationId: string | null;
  isLoading: boolean;
  onSelect: (id: string) => void;
  onNewConversation: () => void;
  onCollapse?: () => void;
}

function formatRelativeTime(dateStr: string): string {
  try {
    const date = new Date(dateStr);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMin = Math.floor(diffMs / 60_000);
    const diffHour = Math.floor(diffMs / 3_600_000);
    const diffDay = Math.floor(diffMs / 86_400_000);

    if (diffMin < 1) return 'Agora';
    if (diffMin < 60) return `${diffMin}min`;
    if (diffHour < 24) return `${diffHour}h`;
    if (diffDay < 7) return `${diffDay}d`;
    return date.toLocaleDateString('pt-BR', { day: '2-digit', month: 'short' });
  } catch {
    return '';
  }
}

export function ConversationList({
  conversations,
  activeConversationId,
  isLoading,
  onSelect,
  onNewConversation,
  onCollapse,
}: ConversationListProps) {
  const [search, setSearch] = useState('');

  const filtered = useMemo(() => {
    if (!search.trim()) return conversations;
    const term = search.toLowerCase();
    return conversations.filter(
      (c) =>
        c.title.toLowerCase().includes(term) ||
        c.last_message_preview.toLowerCase().includes(term)
    );
  }, [conversations, search]);

  return (
    <aside className="flex h-full w-[260px] flex-col border-r border-border bg-parchment">
      {/* Header */}
      <div className="p-3 space-y-2">
        <div className="flex items-center gap-2">
          <button
            onClick={onNewConversation}
            className="flex flex-1 items-center justify-center gap-2 rounded-lg
                       border border-tinta/20 bg-white px-3 py-1.5 text-sm font-medium text-tinta
                       hover:bg-parchment-muted hover:border-tinta/40 transition-colors"
          >
            <Plus size={14} />
            Nova conversa
          </button>
          {onCollapse && (
            <button
              onClick={onCollapse}
              className="rounded p-1.5 text-ink-tertiary hover:bg-parchment-muted transition-colors"
              title="Recolher"
            >
              <PanelLeftClose size={16} />
            </button>
          )}
        </div>

        <div className="relative">
          <Search
            size={14}
            className="absolute left-3 top-1/2 -translate-y-1/2 text-ink-tertiary"
          />
          <input
            type="text"
            placeholder="Buscar conversas..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full rounded-lg border border-border bg-white pl-9 pr-3 py-1.5
                       text-sm placeholder:text-ink-tertiary
                       focus:outline-none focus:ring-2 focus:ring-ochre/30 focus:border-ochre"
          />
        </div>
      </div>

      {/* Conversation list */}
      <div className="flex-1 overflow-y-auto">
        {isLoading ? (
          <div className="space-y-2 p-4">
            {Array.from({ length: 5 }).map((_, i) => (
              <div key={i} className="animate-pulse space-y-2 rounded-lg bg-white p-3">
                <div className="h-3 w-3/4 rounded bg-parchment-muted" />
                <div className="h-2 w-full rounded bg-parchment-muted" />
              </div>
            ))}
          </div>
        ) : filtered.length === 0 ? (
          <div className="flex flex-col items-center justify-center px-4 py-12 text-center">
            <MessageSquare size={32} className="mb-2 text-ink-tertiary" />
            <p className="text-sm text-ink-tertiary">
              {search ? 'Nenhuma conversa encontrada' : 'Nenhuma conversa ainda'}
            </p>
          </div>
        ) : (
          <div className="space-y-0.5 px-2">
            {filtered.map((conv) => {
              const isActive = conv.id === activeConversationId;
              return (
                <button
                  key={conv.id}
                  onClick={() => onSelect(conv.id)}
                  className={`group flex w-full flex-col gap-1 rounded-lg px-3 py-2.5 text-left transition-colors
                    ${
                      isActive
                        ? 'border-l-[3px] border-l-ochre bg-white shadow-sm'
                        : 'border-l-[3px] border-l-transparent hover:bg-white/60'
                    }`}
                >
                  <div className="flex items-center justify-between">
                    <span
                      className={`text-sm font-medium truncate max-w-[180px] ${
                        isActive ? 'text-tinta' : 'text-ink-primary'
                      }`}
                    >
                      {conv.title}
                    </span>
                    <span className="shrink-0 text-xs text-ink-tertiary">
                      {formatRelativeTime(conv.updated_at)}
                    </span>
                  </div>
                  <p className="text-xs text-ink-tertiary truncate">
                    {conv.last_message_preview}
                  </p>
                </button>
              );
            })}
          </div>
        )}
      </div>
    </aside>
  );
}
