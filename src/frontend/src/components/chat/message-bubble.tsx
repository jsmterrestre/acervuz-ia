'use client';

import { useState, useMemo } from 'react';
import { Copy, Download } from 'lucide-react';
import type { Source, ToolResult } from '@/hooks/use-chat';
import {
  CalculoPenaBlock,
  type ResultadoExecucaoPayload,
} from './calculo-pena-block';

interface MessageBubbleProps {
  role: 'user' | 'assistant';
  content: string;
  sources?: Source[];
  toolResults?: ToolResult[];
  createdAt: string;
  isStreaming?: boolean;
  onSourceClick?: (index: number) => void;
}

/** Strip inline [Fonte N] markers — sources are shown in the side panel. */
function renderContentWithSources(
  content: string,
  _onSourceClick?: (index: number) => void
): React.ReactNode[] {
  const cleaned = content.replace(/\s*\[Fonte\s*:?\s*\d+(?:\s*,\s*\d+)*\]/gi, '');
  return [<span key="c">{renderMarkdown(cleaned)}</span>];
}

/** Minimal markdown: bold, inline code, bullet lists, code blocks. */
function renderMarkdown(text: string): React.ReactNode {
  if (!text) return null;

  // Split by code blocks first
  const codeBlockParts = text.split(/(```[\s\S]*?```)/g);

  return codeBlockParts.map((segment, i) => {
    if (segment.startsWith('```') && segment.endsWith('```')) {
      const code = segment.slice(3, -3).replace(/^\w*\n/, '');
      return (
        <pre
          key={i}
          className="my-2 rounded bg-tinta/5 p-3 text-sm overflow-x-auto"
        >
          <code>{code}</code>
        </pre>
      );
    }

    // Process inline elements
    const lines = segment.split('\n');
    return lines.map((line, j) => {
      // Bullet lists
      if (/^\s*[-*]\s/.test(line)) {
        const bulletContent = line.replace(/^\s*[-*]\s/, '');
        return (
          <div key={`${i}-${j}`} className="flex gap-2 pl-2">
            <span className="text-ochre mt-1.5 text-xs">&#9679;</span>
            <span>{renderInline(bulletContent)}</span>
          </div>
        );
      }

      // Numbered lists
      if (/^\s*\d+\.\s/.test(line)) {
        const [, num, listContent] =
          line.match(/^\s*(\d+)\.\s(.*)/) || [];
        return (
          <div key={`${i}-${j}`} className="flex gap-2 pl-2">
            <span className="text-ink-tertiary text-sm font-medium min-w-[1.25rem]">
              {num}.
            </span>
            <span>{renderInline(listContent || '')}</span>
          </div>
        );
      }

      if (line.trim() === '') {
        return <div key={`${i}-${j}`} className="h-2" />;
      }

      return (
        <span key={`${i}-${j}`}>
          {renderInline(line)}
          {j < lines.length - 1 && <br />}
        </span>
      );
    });
  });
}

function renderInline(text: string): React.ReactNode {
  // Bold **text**
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g);
  return parts.map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return (
        <strong key={i} className="font-semibold">
          {part.slice(2, -2)}
        </strong>
      );
    }
    if (part.startsWith('`') && part.endsWith('`')) {
      return (
        <code
          key={i}
          className="rounded bg-tinta/5 px-1 py-0.5 text-sm font-mono"
        >
          {part.slice(1, -1)}
        </code>
      );
    }
    return part;
  });
}

export function MessageBubble({
  role,
  content,
  toolResults,
  createdAt,
  isStreaming,
  onSourceClick,
}: MessageBubbleProps) {
  const [showActions, setShowActions] = useState(false);
  const [copied, setCopied] = useState(false);

  const isUser = role === 'user';

  const formattedTime = useMemo(() => {
    try {
      return new Intl.DateTimeFormat('pt-BR', {
        hour: '2-digit',
        minute: '2-digit',
      }).format(new Date(createdAt));
    } catch {
      return '';
    }
  }, [createdAt]);

  const handleCopy = async () => {
    await navigator.clipboard.writeText(content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleExport = () => {
    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `resposta-acervuz-${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div
      className={`group flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}
      onMouseEnter={() => setShowActions(true)}
      onMouseLeave={() => setShowActions(false)}
    >
      <div className="relative max-w-[75%]">
        {/* Timestamp on hover */}
        <div
          className={`absolute -top-5 text-xs text-ink-tertiary transition-opacity
                      ${showActions ? 'opacity-100' : 'opacity-0'}
                      ${isUser ? 'right-0' : 'left-0'}`}
        >
          {formattedTime}
        </div>

        {/* Bubble */}
        <div
          className={`rounded-2xl px-4 py-3 text-sm leading-relaxed
            ${
              isUser
                ? 'bg-tinta text-ink-inverse rounded-br-md'
                : 'bg-parchment-soft text-ink-primary rounded-bl-md border border-border'
            }`}
        >
          {isUser ? (
            <p className="whitespace-pre-wrap">{content}</p>
          ) : (
            <div className="whitespace-pre-wrap">
              {/* Tool results (cálculo de execução penal etc.) renderizados ANTES do texto */}
              {toolResults?.map((tr, i) => {
                if (
                  tr.tool_name === 'calcular_progressao_pena' &&
                  tr.status === 'ok' &&
                  tr.payload
                ) {
                  return (
                    <CalculoPenaBlock
                      key={tr.tool_call_id ?? `tr-${i}`}
                      payload={tr.payload as unknown as ResultadoExecucaoPayload}
                    />
                  );
                }
                if (tr.status === 'error') {
                  return (
                    <div
                      key={tr.tool_call_id ?? `tr-${i}`}
                      className="my-2 rounded-md border border-rose-300 bg-rose-50 px-3 py-2 text-xs text-rose-900"
                    >
                      Falha ao executar <code>{tr.tool_name}</code>: {tr.error}
                    </div>
                  );
                }
                return null;
              })}
              {renderContentWithSources(content, onSourceClick)}
              {isStreaming && (
                <span className="inline-flex ml-1">
                  <span className="animate-pulse">
                    <span className="inline-block w-1 h-1 bg-ochre rounded-full mx-0.5 animate-bounce [animation-delay:0ms]" />
                    <span className="inline-block w-1 h-1 bg-ochre rounded-full mx-0.5 animate-bounce [animation-delay:150ms]" />
                    <span className="inline-block w-1 h-1 bg-ochre rounded-full mx-0.5 animate-bounce [animation-delay:300ms]" />
                  </span>
                </span>
              )}
            </div>
          )}
        </div>

        {/* Action buttons for assistant messages */}
        {!isUser && !isStreaming && (
          <div
            className={`flex gap-1 mt-1 transition-opacity ${
              showActions ? 'opacity-100' : 'opacity-0'
            }`}
          >
            <button
              onClick={handleCopy}
              className="flex items-center gap-1 rounded px-2 py-1 text-xs text-ink-tertiary
                         hover:bg-parchment-muted hover:text-ink-secondary transition-colors"
            >
              <Copy size={12} />
              {copied ? 'Copiado!' : 'Copiar'}
            </button>
            <button
              onClick={handleExport}
              className="flex items-center gap-1 rounded px-2 py-1 text-xs text-ink-tertiary
                         hover:bg-parchment-muted hover:text-ink-secondary transition-colors"
            >
              <Download size={12} />
              Exportar
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
