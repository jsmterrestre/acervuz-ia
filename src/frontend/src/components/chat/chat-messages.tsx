'use client';

import { useEffect, useRef } from 'react';
import Image from 'next/image';
import { MessageBubble } from './message-bubble';
import type { Message } from '@/hooks/use-chat';

interface ChatMessagesProps {
  messages: Message[];
  streamingContent: string;
  isLoading: boolean;
  onSourceClick: (index: number) => void;
  onSuggestionClick?: (text: string) => void;
}

const SUGGESTIONS = [
  'Quais são os prazos processuais pendentes do cliente X?',
  'Resuma a petição inicial do processo nº 1234567-00.2024.8.26.0100',
  'Quais jurisprudências temos sobre dano moral em relações de consumo?',
  'Gere uma minuta de contestação com base nos precedentes do escritório',
];

export function ChatMessages({
  messages,
  streamingContent,
  isLoading,
  onSourceClick,
  onSuggestionClick,
}: ChatMessagesProps) {
  const bottomRef = useRef<HTMLDivElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  // Auto-scroll on new messages or streaming content
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, streamingContent]);

  // Empty state
  if (messages.length === 0 && !isLoading) {
    return (
      <div className="flex flex-1 flex-col items-center justify-center px-8">
        <Image
          src="/logo-monogram.svg"
          alt="acervuz.ia"
          width={72}
          height={72}
          priority
          className="mb-6 h-16 w-16"
        />
        <h2 className="mb-2 font-display text-2xl font-semibold tracking-display text-tinta">
          acervuz<span className="text-ochre">.ia</span>
        </h2>
        <p className="mb-8 text-center text-sm text-ink-tertiary max-w-md">
          Sobre o que você quer perguntar? Consulte seu acervo de documentos,
          jurisprudências, contratos e peças processuais — a resposta vem com a
          fonte apontada.
        </p>

        <div className="grid w-full max-w-lg grid-cols-1 gap-2 sm:grid-cols-2">
          {SUGGESTIONS.map((s, i) => (
            <button
              key={i}
              onClick={() => onSuggestionClick?.(s)}
              className="rounded-lg border border-border bg-white p-3 text-left text-sm text-ink-secondary
                         hover:border-ochre/40 hover:shadow-sm transition-all"
            >
              {s}
            </button>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div ref={containerRef} className="flex-1 overflow-y-auto px-6 py-4">
      {messages.map((msg) => (
        <MessageBubble
          key={msg.id}
          role={msg.role}
          content={msg.content}
          sources={msg.sources}
          toolResults={msg.tool_results}
          createdAt={msg.created_at}
          onSourceClick={onSourceClick}
        />
      ))}

      {/* Streaming assistant response */}
      {isLoading && (
        <MessageBubble
          role="assistant"
          content={streamingContent}
          createdAt={new Date().toISOString()}
          isStreaming
          onSourceClick={onSourceClick}
        />
      )}

      <div ref={bottomRef} />
    </div>
  );
}
