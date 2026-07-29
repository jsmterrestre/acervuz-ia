'use client';

import { useCallback, useEffect, useState } from 'react';
import { PanelLeftOpen, Plus } from 'lucide-react';
import { useChat } from '@/hooks/use-chat';
import { ConversationList } from '@/components/chat/conversation-list';
import { ChatMessages } from '@/components/chat/chat-messages';
import { ChatInput } from '@/components/chat/chat-input';
import { SourcesPanel } from '@/components/chat/sources-panel';

export default function ChatPage() {
  const {
    conversations,
    activeConversationId,
    messages,
    sources,
    isLoading,
    isLoadingConversations,
    streamingContent,
    highlightedSourceIndex,
    loadConversations,
    selectConversation,
    createNewConversation,
    sendMessage,
    setHighlightedSourceIndex,
  } = useChat();

  const [sourcesPanelCollapsed, setSourcesPanelCollapsed] = useState(true);
  const [listCollapsed, setListCollapsed] = useState(false);

  const handleSuggestionClick = useCallback(
    (text: string) => {
      sendMessage(text, 'qa');
    },
    [sendMessage]
  );

  // Load conversations on mount
  useEffect(() => {
    loadConversations();
  }, [loadConversations]);

  // Scroll the highlighted source card into view
  useEffect(() => {
    if (highlightedSourceIndex !== null) {
      const el = document.getElementById(`source-card-${highlightedSourceIndex}`);
      el?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
  }, [highlightedSourceIndex]);

  return (
    <div className="flex h-full">
      {/* Left: Conversation list (collapsible) */}
      {listCollapsed ? (
        <div className="flex h-full w-10 flex-col items-center border-r border-border bg-parchment py-3 gap-2">
          <button
            onClick={() => setListCollapsed(false)}
            className="rounded p-1.5 text-ink-tertiary hover:bg-parchment-muted transition-colors"
            title="Mostrar conversas"
          >
            <PanelLeftOpen size={16} />
          </button>
          <button
            onClick={createNewConversation}
            className="rounded p-1.5 text-ink-tertiary hover:bg-parchment-muted transition-colors"
            title="Nova conversa"
          >
            <Plus size={16} />
          </button>
        </div>
      ) : (
        <ConversationList
          conversations={conversations}
          activeConversationId={activeConversationId}
          isLoading={isLoadingConversations}
          onSelect={selectConversation}
          onNewConversation={createNewConversation}
          onCollapse={() => setListCollapsed(true)}
        />
      )}

      {/* Center: Chat area */}
      <div className="flex flex-1 flex-col bg-white">
        <ChatMessages
          messages={messages}
          streamingContent={streamingContent}
          isLoading={isLoading}
          onSourceClick={setHighlightedSourceIndex}
          onSuggestionClick={handleSuggestionClick}
        />
        <ChatInput isLoading={isLoading} onSend={sendMessage} />
      </div>

      {/* Right: Sources panel */}
      <SourcesPanel
        sources={sources}
        highlightedIndex={highlightedSourceIndex}
        isCollapsed={sourcesPanelCollapsed}
        onToggleCollapse={() => setSourcesPanelCollapsed((prev) => !prev)}
      />
    </div>
  );
}
