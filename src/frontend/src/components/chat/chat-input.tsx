'use client';

import {
  useState,
  useRef,
  useCallback,
  useEffect,
  type KeyboardEvent,
  type ChangeEvent,
} from 'react';
import {
  Send,
  Paperclip,
  ChevronDown,
  X,
  FileText,
  Loader2,
  CheckCircle2,
  AlertCircle,
} from 'lucide-react';
import { fetchApi } from '@/lib/api';
import type { ChatMode, ChatFilters } from '@/hooks/use-chat';

interface ChatInputProps {
  isLoading: boolean;
  onSend: (
    text: string,
    mode: ChatMode,
    filters?: ChatFilters,
    attachedDocumentIds?: number[]
  ) => void;
}

const MODE_LABELS: Record<ChatMode, string> = {
  qa: 'Q&A',
  summary: 'Resumo',
  draft: 'Minuta',
  checklist: 'Checklist',
};

const MODES: ChatMode[] = ['qa', 'summary', 'draft', 'checklist'];

const MAX_ATTACHMENTS = 3;
const POLL_INTERVAL_MS = 2500;
const POLL_TIMEOUT_MS = 60_000;

type AttachmentStatus =
  | 'uploading'
  | 'processing'
  | 'indexed'
  | 'error';

interface Attachment {
  // Local-only id, used for React keys / removal before the upload returns
  localId: string;
  filename: string;
  status: AttachmentStatus;
  documentId?: number;
  errorMessage?: string;
}

interface UploadResponse {
  id: number;
  filename: string;
  status: string;
}

interface DocumentStatusResponse {
  id: number;
  status: string;
  error_message?: string | null;
}

function mapStatus(raw: string): AttachmentStatus {
  if (raw === 'indexed') return 'indexed';
  if (raw === 'error') return 'error';
  // pending / processing both render as "processing" in the chip
  return 'processing';
}

export function ChatInput({ isLoading, onSend }: ChatInputProps) {
  const [text, setText] = useState('');
  const [mode, setMode] = useState<ChatMode>('qa');
  const [showModeMenu, setShowModeMenu] = useState(false);
  const [showFilters, setShowFilters] = useState(false);
  const [filters, setFilters] = useState<ChatFilters>({});
  const [attachments, setAttachments] = useState<Attachment[]>([]);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  // Track active poll timers so we can cancel them on unmount / removal
  const pollTimersRef = useRef<Map<string, number>>(new Map());

  // Cleanup any in-flight pollers on unmount
  useEffect(() => {
    const timers = pollTimersRef.current;
    return () => {
      timers.forEach((id) => window.clearTimeout(id));
      timers.clear();
    };
  }, []);

  const adjustHeight = useCallback(() => {
    const ta = textareaRef.current;
    if (ta) {
      ta.style.height = 'auto';
      ta.style.height = `${Math.min(ta.scrollHeight, 120)}px`;
    }
  }, []);

  const handleChange = (e: ChangeEvent<HTMLTextAreaElement>) => {
    setText(e.target.value);
    adjustHeight();
  };

  const updateAttachment = useCallback(
    (localId: string, patch: Partial<Attachment>) => {
      setAttachments((prev) =>
        prev.map((a) => (a.localId === localId ? { ...a, ...patch } : a))
      );
    },
    []
  );

  const removeAttachment = useCallback((localId: string) => {
    const timer = pollTimersRef.current.get(localId);
    if (timer) {
      window.clearTimeout(timer);
      pollTimersRef.current.delete(localId);
    }
    setAttachments((prev) => prev.filter((a) => a.localId !== localId));
  }, []);

  // Poll /api/documents/{id} until indexed / error / timeout.
  const pollDocumentStatus = useCallback(
    (localId: string, documentId: number) => {
      const startedAt = Date.now();

      const tick = async () => {
        try {
          const doc = await fetchApi<DocumentStatusResponse>(
            `/api/documents/${documentId}`
          );
          const status = mapStatus(doc.status);
          updateAttachment(localId, {
            status,
            errorMessage:
              status === 'error'
                ? doc.error_message ?? 'Erro ao indexar'
                : undefined,
          });

          if (status === 'indexed' || status === 'error') {
            pollTimersRef.current.delete(localId);
            return;
          }

          if (Date.now() - startedAt > POLL_TIMEOUT_MS) {
            updateAttachment(localId, {
              status: 'error',
              errorMessage: 'Tempo esgotado ao aguardar indexação',
            });
            pollTimersRef.current.delete(localId);
            return;
          }

          const id = window.setTimeout(tick, POLL_INTERVAL_MS);
          pollTimersRef.current.set(localId, id);
        } catch {
          updateAttachment(localId, {
            status: 'error',
            errorMessage: 'Falha ao consultar status',
          });
          pollTimersRef.current.delete(localId);
        }
      };

      const id = window.setTimeout(tick, POLL_INTERVAL_MS);
      pollTimersRef.current.set(localId, id);
    },
    [updateAttachment]
  );

  const handleFileSelected = useCallback(
    async (e: ChangeEvent<HTMLInputElement>) => {
      const files = Array.from(e.target.files ?? []);
      // Reset input so the same file can be picked twice if user removes it
      if (fileInputRef.current) fileInputRef.current.value = '';
      if (files.length === 0) return;

      const remainingSlots = MAX_ATTACHMENTS - attachments.length;
      const toUpload = files.slice(0, Math.max(0, remainingSlots));

      for (const file of toUpload) {
        const localId = `att-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
        setAttachments((prev) => [
          ...prev,
          { localId, filename: file.name, status: 'uploading' },
        ]);

        try {
          const formData = new FormData();
          formData.append('file', file);
          const doc = await fetchApi<UploadResponse>('/api/documents/upload', {
            method: 'POST',
            body: formData,
          });

          updateAttachment(localId, {
            documentId: doc.id,
            status: mapStatus(doc.status),
          });

          if (doc.status !== 'indexed' && doc.status !== 'error') {
            pollDocumentStatus(localId, doc.id);
          }
        } catch (err: unknown) {
          // 409 = doc already exists. Surface a friendly message.
          // We can't recover the existing doc id from the error here, so the
          // user has to remove the chip and use the existing version via the
          // docs panel. Acceptable for MVP — rare for the same user to attach
          // the exact same file twice in one chat session.
          let msg = 'Erro no upload';
          if (
            err &&
            typeof err === 'object' &&
            'status' in err &&
            (err as { status: number }).status === 409
          ) {
            msg = 'Documento já existe no acervo';
          } else if (err instanceof Error) {
            msg = err.message;
          }
          updateAttachment(localId, {
            status: 'error',
            errorMessage: msg,
          });
        }
      }
    },
    [attachments.length, updateAttachment, pollDocumentStatus]
  );

  const handleAttachClick = () => {
    if (attachments.length >= MAX_ATTACHMENTS) return;
    fileInputRef.current?.click();
  };

  const hasPendingAttachments = attachments.some(
    (a) => a.status === 'uploading' || a.status === 'processing'
  );
  const hasErrorAttachments = attachments.some((a) => a.status === 'error');
  const readyDocumentIds = attachments
    .filter((a) => a.status === 'indexed' && a.documentId !== undefined)
    .map((a) => a.documentId as number);

  const handleSend = () => {
    if (!text.trim() || isLoading) return;
    // Block send while any attachment is still uploading/indexing.
    if (hasPendingAttachments) return;

    const activeFilters = Object.fromEntries(
      Object.entries(filters).filter(([, v]) => v)
    ) as ChatFilters;

    // Errored attachments are silently dropped (user already sees the chip).
    const docIds = readyDocumentIds.length > 0 ? readyDocumentIds : undefined;

    onSend(
      text.trim(),
      mode,
      Object.keys(activeFilters).length > 0 ? activeFilters : undefined,
      docIds
    );
    setText('');
    setAttachments([]);
    pollTimersRef.current.forEach((id) => window.clearTimeout(id));
    pollTimersRef.current.clear();
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const removeFilter = (key: keyof ChatFilters) => {
    setFilters((prev) => {
      const copy = { ...prev };
      delete copy[key];
      return copy;
    });
  };

  const canSend =
    text.trim().length > 0 && !isLoading && !hasPendingAttachments;

  return (
    <div className="border-t border-border bg-white px-6 py-4">
      {/* Hidden native file input */}
      <input
        ref={fileInputRef}
        type="file"
        accept="application/pdf,.pdf,.docx,.txt,.html,.odt"
        multiple
        hidden
        onChange={handleFileSelected}
      />

      {/* Attachment chips */}
      {attachments.length > 0 && (
        <div className="mb-3 flex flex-wrap items-center gap-2">
          {attachments.map((att) => {
            const isErr = att.status === 'error';
            const isReady = att.status === 'indexed';
            const isBusy =
              att.status === 'uploading' || att.status === 'processing';

            const baseCls =
              'inline-flex items-center gap-2 rounded-lg border px-3 py-1.5 text-xs max-w-[260px]';
            const stateCls = isErr
              ? 'border-red-300 bg-red-50 text-red-700'
              : isReady
              ? 'border-emerald-300 bg-emerald-50 text-emerald-800'
              : 'border-ochre/30 bg-ochre/10 text-tinta';

            return (
              <span
                key={att.localId}
                className={`${baseCls} ${stateCls}`}
                title={
                  att.status === 'error'
                    ? att.errorMessage
                    : att.status === 'uploading'
                    ? 'Enviando...'
                    : att.status === 'processing'
                    ? 'Indexando...'
                    : 'Pronto'
                }
              >
                {isBusy ? (
                  <Loader2 size={12} className="animate-spin shrink-0" />
                ) : isErr ? (
                  <AlertCircle size={12} className="shrink-0" />
                ) : isReady ? (
                  <CheckCircle2 size={12} className="shrink-0" />
                ) : (
                  <FileText size={12} className="shrink-0" />
                )}
                <span className="truncate font-medium">{att.filename}</span>
                <span className="text-[10px] opacity-70 shrink-0">
                  {att.status === 'uploading'
                    ? 'enviando'
                    : att.status === 'processing'
                    ? 'indexando'
                    : att.status === 'indexed'
                    ? 'pronto'
                    : 'erro'}
                </span>
                <button
                  type="button"
                  onClick={() => removeAttachment(att.localId)}
                  className="ml-1 opacity-60 hover:opacity-100 shrink-0"
                  title="Remover anexo"
                >
                  <X size={12} />
                </button>
              </span>
            );
          })}
          {hasErrorAttachments && (
            <span className="text-[11px] text-red-600">
              Anexos com erro serão ignorados ao enviar.
            </span>
          )}
        </div>
      )}

      {/* Filter chips */}
      {showFilters && (
        <div className="mb-3 flex flex-wrap items-center gap-2">
          {(['client', 'case_number', 'doc_type'] as const).map((key) => {
            const labels: Record<string, string> = {
              client: 'Cliente',
              case_number: 'Processo',
              doc_type: 'Tipo',
            };
            if (filters[key]) {
              return (
                <span
                  key={key}
                  className="inline-flex items-center gap-1 rounded-full border border-ochre/30
                             bg-ochre/10 px-3 py-1 text-xs font-medium text-tinta"
                >
                  {labels[key]}: {filters[key]}
                  <button onClick={() => removeFilter(key)}>
                    <X size={12} />
                  </button>
                </span>
              );
            }
            return (
              <button
                key={key}
                onClick={() =>
                  setFilters((prev) => ({
                    ...prev,
                    [key]: `filtro_${key}`,
                  }))
                }
                className="rounded-full border border-dashed border-border px-3 py-1 text-xs
                           text-ink-tertiary hover:border-ochre/40 hover:text-ink-secondary
                           transition-colors"
              >
                + {labels[key]}
              </button>
            );
          })}
          <button
            onClick={() => setShowFilters(false)}
            className="ml-auto text-xs text-ink-tertiary hover:text-ink-secondary"
          >
            Ocultar filtros
          </button>
        </div>
      )}

      <div className="flex items-end gap-2">
        {/* Attach file button */}
        <button
          type="button"
          onClick={handleAttachClick}
          disabled={attachments.length >= MAX_ATTACHMENTS}
          className="mb-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-lg
                     text-ink-tertiary hover:bg-parchment-muted hover:text-ink-secondary
                     transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
          title={
            attachments.length >= MAX_ATTACHMENTS
              ? `Máximo de ${MAX_ATTACHMENTS} anexos`
              : 'Anexar arquivo'
          }
        >
          <Paperclip size={18} />
        </button>

        {/* Text area */}
        <div className="flex flex-1 flex-col rounded-xl border border-border bg-parchment
                        focus-within:ring-2 focus-within:ring-ochre/30 focus-within:border-ochre
                        transition-all">
          <textarea
            ref={textareaRef}
            value={text}
            onChange={handleChange}
            onKeyDown={handleKeyDown}
            placeholder="Faça sua pergunta sobre o acervo..."
            disabled={isLoading}
            rows={1}
            className="max-h-[120px] min-h-[40px] w-full resize-none bg-transparent px-4 py-2.5
                       text-sm text-ink-primary placeholder:text-ink-tertiary
                       focus:outline-none disabled:opacity-50"
          />

          {/* Bottom bar inside textarea container */}
          <div className="flex items-center justify-between border-t border-border/50 px-3 py-1.5">
            {/* Mode selector */}
            <div className="relative">
              <button
                type="button"
                onClick={() => setShowModeMenu(!showModeMenu)}
                className="flex items-center gap-1 rounded px-2 py-1 text-xs font-medium
                           text-ink-tertiary hover:bg-white hover:text-ink-secondary
                           transition-colors"
              >
                {MODE_LABELS[mode]}
                <ChevronDown size={12} />
              </button>

              {showModeMenu && (
                <div className="absolute bottom-full left-0 mb-1 w-32 rounded-lg border border-border
                                bg-white py-1 shadow-lg z-10">
                  {MODES.map((m) => (
                    <button
                      key={m}
                      onClick={() => {
                        setMode(m);
                        setShowModeMenu(false);
                      }}
                      className={`flex w-full px-3 py-1.5 text-left text-xs transition-colors
                        ${
                          m === mode
                            ? 'bg-ochre/10 font-medium text-tinta'
                            : 'text-ink-secondary hover:bg-parchment-muted'
                        }`}
                    >
                      {MODE_LABELS[m]}
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Filter toggle */}
            <button
              type="button"
              onClick={() => setShowFilters(!showFilters)}
              className="text-xs text-ink-tertiary hover:text-ink-secondary transition-colors"
            >
              Filtros
            </button>
          </div>
        </div>

        {/* Send button */}
        <button
          type="button"
          onClick={handleSend}
          disabled={!canSend}
          className="mb-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-lg
                     bg-tinta text-white transition-colors
                     hover:bg-tinta-light
                     disabled:opacity-40 disabled:cursor-not-allowed"
          title={
            hasPendingAttachments
              ? 'Aguarde os anexos terminarem de indexar'
              : 'Enviar'
          }
        >
          {isLoading ? (
            <div className="h-4 w-4 animate-spin rounded-full border-2 border-white/30 border-t-white" />
          ) : (
            <Send size={16} />
          )}
        </button>
      </div>

      {isLoading && (
        <p className="mt-2 text-center text-xs text-ink-tertiary animate-pulse">
          Lendo o acervo...
        </p>
      )}
      {!isLoading && hasPendingAttachments && (
        <p className="mt-2 text-center text-xs text-ink-tertiary">
          Indexando anexos... o envio será liberado quando ficarem prontos.
        </p>
      )}
    </div>
  );
}
