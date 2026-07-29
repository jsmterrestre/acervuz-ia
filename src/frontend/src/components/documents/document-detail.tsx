"use client";

import { useState, useEffect, useCallback } from "react";
import {
  X,
  FileText,
  Save,
  Trash2,
  RefreshCw,
  Loader2,
  CheckCircle2,
  Clock,
  AlertCircle,
  Upload,
  Cpu,
  Database,
  Layers,
  Tag,
} from "lucide-react";
import { type DocumentItem } from "@/hooks/use-documents";
import { getFileIcon, getStatusBadge, formatFileSize, formatDate } from "./document-card";

const DOC_TYPES = [
  { value: "", label: "Nenhum" },
  { value: "Contrato", label: "Contrato" },
  { value: "Petição", label: "Petição" },
  { value: "Parecer", label: "Parecer" },
  { value: "Documento Interno", label: "Documento Interno" },
  { value: "Jurisprudência", label: "Jurisprudência" },
  { value: "Outro", label: "Outro" },
];

interface DocumentDetailProps {
  document: DocumentItem | null;
  open: boolean;
  onClose: () => void;
  onUpdateMetadata: (
    docId: string,
    metadata: {
      client_name?: string;
      case_number?: string;
      doc_type?: string;
      tags?: string[];
    }
  ) => Promise<unknown>;
  onDelete: (docId: string) => Promise<void>;
  onRefresh: () => void;
}

function TimelineStep({
  label,
  icon: Icon,
  active,
  completed,
  error,
  timestamp,
}: {
  label: string;
  icon: React.ElementType;
  active: boolean;
  completed: boolean;
  error?: boolean;
  timestamp?: string | null;
}) {
  const colorClass = error
    ? "text-selo bg-selo/10"
    : completed
      ? "text-carimbo bg-carimbo/10"
      : active
        ? "text-warning bg-warning/10"
        : "text-ink-tertiary bg-parchment-muted";

  return (
    <div className="flex items-center gap-3">
      <div className={`p-2 rounded-full ${colorClass}`}>
        <Icon className="h-4 w-4" />
      </div>
      <div>
        <p className="text-sm font-medium text-ink-primary">{label}</p>
        {timestamp && <p className="text-xs text-ink-tertiary">{formatDate(timestamp)}</p>}
      </div>
    </div>
  );
}

export function DocumentDetail({
  document,
  open,
  onClose,
  onUpdateMetadata,
  onDelete,
  onRefresh,
}: DocumentDetailProps) {
  const [clientName, setClientName] = useState("");
  const [caseNumber, setCaseNumber] = useState("");
  const [docType, setDocType] = useState("");
  const [tagsInput, setTagsInput] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);

  useEffect(() => {
    if (document) {
      setClientName(document.client_name || "");
      setCaseNumber(document.case_number || "");
      setDocType(document.doc_type || "");
      setTagsInput(document.tags?.join(", ") || "");
      setShowDeleteConfirm(false);
      setSaveSuccess(false);
    }
  }, [document]);

  const handleSave = useCallback(async () => {
    if (!document) return;
    setIsSaving(true);
    setSaveSuccess(false);

    try {
      const tags = tagsInput
        .split(",")
        .map((t) => t.trim())
        .filter(Boolean);

      await onUpdateMetadata(document.id, {
        client_name: clientName,
        case_number: caseNumber,
        doc_type: docType,
        tags,
      });
      setSaveSuccess(true);
      onRefresh();
      setTimeout(() => setSaveSuccess(false), 2000);
    } catch {
      // Error handling done by parent
    } finally {
      setIsSaving(false);
    }
  }, [document, clientName, caseNumber, docType, tagsInput, onUpdateMetadata, onRefresh]);

  const handleDelete = useCallback(async () => {
    if (!document) return;
    setIsDeleting(true);
    try {
      await onDelete(document.id);
      onClose();
      onRefresh();
    } catch {
      // Error handling done by parent
    } finally {
      setIsDeleting(false);
    }
  }, [document, onDelete, onClose, onRefresh]);

  const removeTag = useCallback(
    (tagToRemove: string) => {
      const tags = tagsInput
        .split(",")
        .map((t) => t.trim())
        .filter((t) => t && t !== tagToRemove);
      setTagsInput(tags.join(", "));
    },
    [tagsInput]
  );

  if (!open || !document) return null;

  const currentTags = tagsInput
    .split(",")
    .map((t) => t.trim())
    .filter(Boolean);

  const isIndexed = document.status === "indexed";
  const isProcessing = document.status === "processing";
  const isError = document.status === "error";

  return (
    <div className="fixed inset-0 z-50 flex justify-end">
      {/* Backdrop */}
      <div className="absolute inset-0 bg-black/40 backdrop-blur-sm" onClick={onClose} />

      {/* Panel */}
      <div className="relative bg-white w-full max-w-xl shadow-2xl overflow-y-auto">
        {/* Header */}
        <div className="sticky top-0 z-10 bg-white border-b border-border px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3 min-w-0">
              <div className="p-2 rounded-lg bg-parchment">
                {getFileIcon(document.mime_type)}
              </div>
              <div className="min-w-0">
                <h2 className="text-base font-semibold text-tinta truncate">
                  {document.filename}
                </h2>
                <p className="text-xs text-ink-tertiary">
                  {formatFileSize(document.size)} — Enviado em {formatDate(document.created_at)}
                </p>
              </div>
            </div>
            <button
              onClick={onClose}
              className="p-1.5 rounded-lg hover:bg-parchment-muted text-ink-tertiary hover:text-ink-primary transition-colors"
            >
              <X className="h-5 w-5" />
            </button>
          </div>
        </div>

        <div className="px-6 py-5 space-y-6">
          {/* Status */}
          <div>
            <h3 className="text-sm font-semibold text-tinta mb-3">Status do processamento</h3>
            <div className="space-y-3">
              <TimelineStep
                label="Upload concluído"
                icon={Upload}
                active={false}
                completed={true}
                timestamp={document.created_at}
              />
              <div className="ml-4 w-px h-4 bg-border" />
              <TimelineStep
                label="Processando conteúdo"
                icon={Cpu}
                active={isProcessing}
                completed={isIndexed}
                error={isError}
              />
              {isError && document.error_message && (
                <div className="ml-11 p-3 rounded-lg bg-selo/5 border border-selo/20">
                  <p className="text-xs text-selo">{document.error_message}</p>
                  <button className="mt-2 inline-flex items-center gap-1.5 text-xs font-medium text-selo hover:text-selo/80 transition-colors">
                    <RefreshCw className="h-3 w-3" />
                    Reprocessar
                  </button>
                </div>
              )}
              <div className="ml-4 w-px h-4 bg-border" />
              <TimelineStep
                label="Indexado para busca"
                icon={Database}
                active={false}
                completed={isIndexed}
                timestamp={document.indexed_at}
              />
            </div>

            {isIndexed && document.chunk_count > 0 && (
              <div className="mt-3 flex items-center gap-2 px-3 py-2 rounded-lg bg-carimbo/5 border border-carimbo/20">
                <Layers className="h-4 w-4 text-carimbo" />
                <span className="text-sm text-carimbo font-medium">
                  {document.chunk_count} trechos indexados
                </span>
              </div>
            )}
          </div>

          {/* Current Status Badge */}
          <div className="flex items-center gap-2">
            <span className="text-xs text-ink-tertiary">Status atual:</span>
            {getStatusBadge(document.status)}
          </div>

          {/* Metadata Edit */}
          <div>
            <h3 className="text-sm font-semibold text-tinta mb-3">Metadados</h3>
            <div className="space-y-3">
              <div>
                <label className="block text-xs font-medium text-ink-tertiary mb-1">Cliente</label>
                <input
                  type="text"
                  value={clientName}
                  onChange={(e) => setClientName(e.target.value)}
                  placeholder="Nome do cliente"
                  className="w-full px-3 py-2 rounded-lg border border-border text-sm text-ink-primary placeholder:text-ink-tertiary focus:outline-none focus:ring-2 focus:ring-ochre/30 focus:border-ochre"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-ink-tertiary mb-1">
                  Número do caso
                </label>
                <input
                  type="text"
                  value={caseNumber}
                  onChange={(e) => setCaseNumber(e.target.value)}
                  placeholder="Ex: 0001234-56.2024"
                  className="w-full px-3 py-2 rounded-lg border border-border text-sm text-ink-primary placeholder:text-ink-tertiary focus:outline-none focus:ring-2 focus:ring-ochre/30 focus:border-ochre"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-ink-tertiary mb-1">
                  Tipo de documento
                </label>
                <select
                  value={docType}
                  onChange={(e) => setDocType(e.target.value)}
                  className="w-full px-3 py-2 rounded-lg border border-border text-sm text-ink-primary focus:outline-none focus:ring-2 focus:ring-ochre/30 focus:border-ochre"
                >
                  {DOC_TYPES.map((t) => (
                    <option key={t.value} value={t.value}>
                      {t.label}
                    </option>
                  ))}
                </select>
              </div>

              {/* Tags */}
              <div>
                <label className="block text-xs font-medium text-ink-tertiary mb-1">Tags</label>
                {currentTags.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 mb-2">
                    {currentTags.map((tag) => (
                      <span
                        key={tag}
                        className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-parchment-muted text-xs text-ink-secondary"
                      >
                        <Tag className="h-3 w-3 text-ink-tertiary" />
                        {tag}
                        <button
                          onClick={() => removeTag(tag)}
                          className="hover:text-selo transition-colors"
                        >
                          <X className="h-3 w-3" />
                        </button>
                      </span>
                    ))}
                  </div>
                )}
                <input
                  type="text"
                  value={tagsInput}
                  onChange={(e) => setTagsInput(e.target.value)}
                  placeholder="Separadas por vírgula"
                  className="w-full px-3 py-2 rounded-lg border border-border text-sm text-ink-primary placeholder:text-ink-tertiary focus:outline-none focus:ring-2 focus:ring-ochre/30 focus:border-ochre"
                />
              </div>
            </div>

            {/* Save Button */}
            <button
              onClick={handleSave}
              disabled={isSaving}
              className="mt-4 w-full flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg text-sm font-medium bg-tinta text-white hover:bg-tinta/90 transition-colors disabled:opacity-50"
            >
              {isSaving ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : saveSuccess ? (
                <CheckCircle2 className="h-4 w-4 text-carimbo" />
              ) : (
                <Save className="h-4 w-4" />
              )}
              {isSaving ? "Salvando..." : saveSuccess ? "Salvo!" : "Salvar alterações"}
            </button>
          </div>

          {/* File Details */}
          <div>
            <h3 className="text-sm font-semibold text-tinta mb-3">Detalhes do arquivo</h3>
            <dl className="space-y-2 text-sm">
              <div className="flex justify-between">
                <dt className="text-ink-tertiary">Tipo MIME</dt>
                <dd className="text-ink-primary font-mono text-xs">{document.mime_type}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-ink-tertiary">Hash</dt>
                <dd className="text-ink-primary font-mono text-xs truncate max-w-[200px]">
                  {document.file_hash}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-ink-tertiary">Enviado por</dt>
                <dd className="text-ink-primary">{document.uploaded_by}</dd>
              </div>
            </dl>
          </div>

          {/* Danger Zone */}
          <div className="pt-4 border-t border-border">
            {!showDeleteConfirm ? (
              <button
                onClick={() => setShowDeleteConfirm(true)}
                className="flex items-center gap-2 text-sm text-selo hover:text-selo/80 font-medium transition-colors"
              >
                <Trash2 className="h-4 w-4" />
                Excluir documento
              </button>
            ) : (
              <div className="p-4 rounded-lg bg-selo/5 border border-selo/20 space-y-3">
                <p className="text-sm text-selo font-medium">
                  Tem certeza que deseja excluir este documento? Esta ação não pode ser desfeita.
                </p>
                <div className="flex gap-2">
                  <button
                    onClick={handleDelete}
                    disabled={isDeleting}
                    className="flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium bg-selo text-white hover:bg-selo/90 transition-colors disabled:opacity-50"
                  >
                    {isDeleting ? (
                      <Loader2 className="h-4 w-4 animate-spin" />
                    ) : (
                      <Trash2 className="h-4 w-4" />
                    )}
                    {isDeleting ? "Excluindo..." : "Confirmar exclusão"}
                  </button>
                  <button
                    onClick={() => setShowDeleteConfirm(false)}
                    disabled={isDeleting}
                    className="px-4 py-2 rounded-lg text-sm font-medium text-ink-secondary hover:bg-parchment-muted transition-colors"
                  >
                    Cancelar
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
