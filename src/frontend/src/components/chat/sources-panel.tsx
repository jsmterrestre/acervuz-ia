'use client';

import { useState } from 'react';
import { FileText, ChevronDown, ChevronRight, PanelRightClose } from 'lucide-react';
import type { Source } from '@/hooks/use-chat';

interface SourcesPanelProps {
  sources: Source[];
  highlightedIndex: number | null;
  isCollapsed: boolean;
  onToggleCollapse: () => void;
}

function RelevanceBar({ score }: { score: number }) {
  const percentage = Math.round(score * 100);
  return (
    <div className="flex items-center gap-2">
      <div className="h-1.5 flex-1 rounded-full bg-parchment-muted overflow-hidden">
        <div
          className="h-full rounded-full bg-ochre transition-all"
          style={{ width: `${percentage}%` }}
        />
      </div>
      <span className="text-[10px] text-ink-tertiary font-medium">{percentage}%</span>
    </div>
  );
}

function SourceCard({
  source,
  index,
  isHighlighted,
}: {
  source: Source;
  index: number;
  isHighlighted: boolean;
}) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div
      id={`source-card-${index}`}
      className={`rounded-md border bg-white transition-colors
        ${isHighlighted ? 'border-ochre/60 shadow-sm' : 'border-border'}`}
    >
      {/* Header — always visible, compact */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="flex w-full items-start gap-2 p-2.5 text-left hover:bg-parchment-muted/40 transition-colors"
      >
        <FileText size={13} className="mt-0.5 shrink-0 text-ink-tertiary" />
        <div className="flex-1 min-w-0">
          <div className="flex items-baseline gap-1.5">
            <span className="text-[11px] font-semibold text-ink-tertiary">{index + 1}.</span>
            <span className="text-xs font-medium text-ink-primary truncate">
              {source.document_name}
            </span>
          </div>
          {source.page_number && (
            <span className="text-[10px] text-ink-tertiary">
              pág. {source.page_number}
            </span>
          )}
        </div>
        {expanded ? (
          <ChevronDown size={12} className="mt-1 shrink-0 text-ink-tertiary" />
        ) : (
          <ChevronRight size={12} className="mt-1 shrink-0 text-ink-tertiary" />
        )}
      </button>

      {/* Detail — on expand */}
      {expanded && (
        <div className="border-t border-border px-2.5 pb-2.5 pt-2 space-y-2">
          <p className="text-xs text-ink-secondary leading-relaxed">
            {source.snippet}
          </p>
          <RelevanceBar score={source.relevance_score} />
        </div>
      )}
    </div>
  );
}

export function SourcesPanel({
  sources,
  highlightedIndex,
  isCollapsed,
  onToggleCollapse,
}: SourcesPanelProps) {
  if (isCollapsed) {
    return (
      <button
        onClick={onToggleCollapse}
        className="flex h-full w-10 flex-col items-center justify-start border-l border-border
                   bg-parchment pt-4 hover:bg-parchment-muted transition-colors"
        title="Abrir painel de fontes"
      >
        <PanelRightClose size={16} className="text-ink-tertiary rotate-180" />
      </button>
    );
  }

  return (
    <aside className="flex h-full w-[320px] flex-col border-l border-border bg-parchment">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-border px-4 py-3">
        <div className="flex items-center gap-2">
          <h3 className="text-sm font-semibold text-tinta">
            Fontes consultadas
          </h3>
          {sources.length > 0 && (
            <span className="flex h-5 min-w-[20px] items-center justify-center rounded-full
                             bg-ochre/15 px-1.5 text-[10px] font-semibold text-ochre">
              {sources.length}
            </span>
          )}
        </div>
        <button
          onClick={onToggleCollapse}
          className="rounded p-1 text-ink-tertiary hover:bg-parchment-muted transition-colors"
          title="Recolher painel"
        >
          <PanelRightClose size={16} />
        </button>
      </div>

      {/* Source cards */}
      <div className="flex-1 overflow-y-auto p-3 space-y-2">
        {sources.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-16 text-center">
            <FileText size={28} className="mb-2 text-ink-tertiary/50" />
            <p className="text-xs text-ink-tertiary">
              As fontes consultadas aparecerão aqui quando você fizer uma
              pergunta.
            </p>
          </div>
        ) : (
          sources.map((source, i) => (
            <SourceCard
              key={`${source.document_id}-${i}`}
              source={source}
              index={i}
              isHighlighted={highlightedIndex === i}
            />
          ))
        )}
      </div>
    </aside>
  );
}
