"use client";

import { useState, useCallback, useRef } from "react";
import {
  X,
  Upload,
  FileText,
  CheckCircle2,
  AlertCircle,
  Trash2,
  Loader2,
} from "lucide-react";

const ACCEPTED_TYPES = [
  "application/pdf",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  "text/plain",
  "text/html",
];

const ACCEPTED_EXTENSIONS = [".pdf", ".docx", ".txt", ".html"];
const MAX_SIZE = 100 * 1024 * 1024; // 100MB

const DOC_TYPES = [
  { value: "", label: "Selecione o tipo" },
  { value: "Contrato", label: "Contrato" },
  { value: "Petição", label: "Petição" },
  { value: "Parecer", label: "Parecer" },
  { value: "Documento Interno", label: "Documento Interno" },
  { value: "Jurisprudência", label: "Jurisprudência" },
  { value: "Outro", label: "Outro" },
];

interface FileEntry {
  file: File;
  clientName: string;
  caseNumber: string;
  docType: string;
  tags: string;
  status: "pending" | "uploading" | "success" | "error";
  progress: number;
  errorMessage?: string;
}

interface UploadModalProps {
  open: boolean;
  onClose: () => void;
  onUpload: (
    file: File,
    metadata: {
      client_name: string;
      case_number: string;
      doc_type: string;
      tags: string[];
    }
  ) => Promise<unknown>;
  onComplete: () => void;
}

function formatSize(bytes: number) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export function UploadModal({ open, onClose, onUpload, onComplete }: UploadModalProps) {
  const [files, setFiles] = useState<FileEntry[]>([]);
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const addFiles = useCallback((newFiles: FileList | File[]) => {
    const entries: FileEntry[] = [];
    for (let i = 0; i < newFiles.length; i++) {
      const file = newFiles[i];
      const ext = "." + file.name.split(".").pop()?.toLowerCase();
      if (!ACCEPTED_TYPES.includes(file.type) && !ACCEPTED_EXTENSIONS.includes(ext)) continue;
      if (file.size > MAX_SIZE) continue;
      entries.push({
        file,
        clientName: "",
        caseNumber: "",
        docType: "",
        tags: "",
        status: "pending",
        progress: 0,
      });
    }
    setFiles((prev) => [...prev, ...entries]);
  }, []);

  const removeFile = useCallback((index: number) => {
    setFiles((prev) => prev.filter((_, i) => i !== index));
  }, []);

  const updateFile = useCallback(
    (index: number, updates: Partial<FileEntry>) => {
      setFiles((prev) => prev.map((f, i) => (i === index ? { ...f, ...updates } : f)));
    },
    []
  );

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setIsDragging(false);
      if (e.dataTransfer.files) {
        addFiles(e.dataTransfer.files);
      }
    },
    [addFiles]
  );

  const handleSubmit = async () => {
    if (files.length === 0) return;
    setIsUploading(true);

    for (let i = 0; i < files.length; i++) {
      const entry = files[i];
      if (entry.status === "success") continue;

      updateFile(i, { status: "uploading", progress: 30 });

      try {
        const tags = entry.tags
          .split(",")
          .map((t) => t.trim())
          .filter(Boolean);

        await onUpload(entry.file, {
          client_name: entry.clientName,
          case_number: entry.caseNumber,
          doc_type: entry.docType,
          tags,
        });

        updateFile(i, { status: "success", progress: 100 });
      } catch (err: unknown) {
        updateFile(i, {
          status: "error",
          progress: 0,
          errorMessage: err instanceof Error ? err.message : "Falha no upload",
        });
      }
    }

    setIsUploading(false);
    onComplete();
  };

  const handleClose = () => {
    if (isUploading) return;
    setFiles([]);
    onClose();
  };

  const allDone = files.length > 0 && files.every((f) => f.status === "success");
  const hasPending = files.some((f) => f.status === "pending" || f.status === "error");

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      {/* Backdrop */}
      <div className="absolute inset-0 bg-black/50 backdrop-blur-sm" onClick={handleClose} />

      {/* Modal */}
      <div className="relative bg-white rounded-2xl shadow-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto mx-4">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-border">
          <h2 className="text-lg font-semibold text-tinta">Enviar documentos</h2>
          <button
            onClick={handleClose}
            disabled={isUploading}
            className="p-1.5 rounded-lg hover:bg-parchment-muted text-ink-tertiary hover:text-ink-primary transition-colors disabled:opacity-50"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="px-6 py-5 space-y-5">
          {/* Drop Zone */}
          <div
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            onClick={() => inputRef.current?.click()}
            className={`relative border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200 ${
              isDragging
                ? "border-ochre bg-ochre/5"
                : "border-border hover:border-ochre/60 hover:bg-parchment"
            }`}
          >
            <Upload
              className={`h-10 w-10 mx-auto mb-3 ${isDragging ? "text-ochre" : "text-ink-tertiary"}`}
            />
            <p className="text-sm font-medium text-ink-secondary mb-1">
              Arraste arquivos ou clique para selecionar
            </p>
            <p className="text-xs text-ink-tertiary">
              PDF, DOCX, TXT, HTML — Tamanho máximo: 100MB
            </p>
            <input
              ref={inputRef}
              type="file"
              multiple
              accept=".pdf,.docx,.txt,.html"
              onChange={(e) => {
                if (e.target.files) addFiles(e.target.files);
                e.target.value = "";
              }}
              className="hidden"
            />
          </div>

          {/* File List */}
          {files.length > 0 && (
            <div className="space-y-4">
              {files.map((entry, index) => (
                <div
                  key={`${entry.file.name}-${index}`}
                  className="rounded-xl border border-border p-4 space-y-3"
                >
                  {/* File Info Header */}
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3 min-w-0">
                      <FileText className="h-5 w-5 text-ink-tertiary flex-shrink-0" />
                      <div className="min-w-0">
                        <p className="text-sm font-medium text-ink-primary truncate">
                          {entry.file.name}
                        </p>
                        <p className="text-xs text-ink-tertiary">{formatSize(entry.file.size)}</p>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      {entry.status === "success" && (
                        <CheckCircle2 className="h-5 w-5 text-carimbo" />
                      )}
                      {entry.status === "error" && (
                        <div className="flex items-center gap-1">
                          <AlertCircle className="h-5 w-5 text-selo" />
                          <span className="text-xs text-selo">{entry.errorMessage}</span>
                        </div>
                      )}
                      {entry.status === "uploading" && (
                        <Loader2 className="h-5 w-5 text-ochre animate-spin" />
                      )}
                      {(entry.status === "pending" || entry.status === "error") && !isUploading && (
                        <button
                          onClick={() => removeFile(index)}
                          className="p-1 rounded hover:bg-parchment-muted text-ink-tertiary hover:text-selo transition-colors"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      )}
                    </div>
                  </div>

                  {/* Progress Bar */}
                  {entry.status === "uploading" && (
                    <div className="h-1.5 bg-parchment-muted rounded-full overflow-hidden">
                      <div
                        className="h-full bg-ochre rounded-full transition-all duration-500"
                        style={{ width: `${entry.progress}%` }}
                      />
                    </div>
                  )}

                  {/* Metadata Fields (only when pending) */}
                  {(entry.status === "pending" || entry.status === "error") && (
                    <div className="grid grid-cols-2 gap-3">
                      <div>
                        <label className="block text-xs font-medium text-ink-tertiary mb-1">
                          Cliente
                        </label>
                        <input
                          type="text"
                          placeholder="Nome do cliente"
                          value={entry.clientName}
                          onChange={(e) => updateFile(index, { clientName: e.target.value })}
                          disabled={isUploading}
                          className="w-full px-3 py-2 rounded-lg border border-border text-sm text-ink-primary placeholder:text-ink-tertiary focus:outline-none focus:ring-2 focus:ring-ochre/30 focus:border-ochre disabled:opacity-50"
                        />
                      </div>
                      <div>
                        <label className="block text-xs font-medium text-ink-tertiary mb-1">
                          Número do caso
                        </label>
                        <input
                          type="text"
                          placeholder="Ex: 0001234-56.2024"
                          value={entry.caseNumber}
                          onChange={(e) => updateFile(index, { caseNumber: e.target.value })}
                          disabled={isUploading}
                          className="w-full px-3 py-2 rounded-lg border border-border text-sm text-ink-primary placeholder:text-ink-tertiary focus:outline-none focus:ring-2 focus:ring-ochre/30 focus:border-ochre disabled:opacity-50"
                        />
                      </div>
                      <div>
                        <label className="block text-xs font-medium text-ink-tertiary mb-1">
                          Tipo de documento
                        </label>
                        <select
                          value={entry.docType}
                          onChange={(e) => updateFile(index, { docType: e.target.value })}
                          disabled={isUploading}
                          className="w-full px-3 py-2 rounded-lg border border-border text-sm text-ink-primary focus:outline-none focus:ring-2 focus:ring-ochre/30 focus:border-ochre disabled:opacity-50"
                        >
                          {DOC_TYPES.map((t) => (
                            <option key={t.value} value={t.value}>
                              {t.label}
                            </option>
                          ))}
                        </select>
                      </div>
                      <div>
                        <label className="block text-xs font-medium text-ink-tertiary mb-1">
                          Tags
                        </label>
                        <input
                          type="text"
                          placeholder="Separadas por vírgula"
                          value={entry.tags}
                          onChange={(e) => updateFile(index, { tags: e.target.value })}
                          disabled={isUploading}
                          className="w-full px-3 py-2 rounded-lg border border-border text-sm text-ink-primary placeholder:text-ink-tertiary focus:outline-none focus:ring-2 focus:ring-ochre/30 focus:border-ochre disabled:opacity-50"
                        />
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="flex items-center justify-end gap-3 px-6 py-4 border-t border-border">
          <button
            onClick={handleClose}
            disabled={isUploading}
            className="px-4 py-2.5 rounded-lg text-sm font-medium text-ink-secondary hover:bg-parchment-muted transition-colors disabled:opacity-50"
          >
            {allDone ? "Fechar" : "Cancelar"}
          </button>
          {!allDone && (
            <button
              onClick={handleSubmit}
              disabled={!hasPending || isUploading || files.length === 0}
              className="px-5 py-2.5 rounded-lg text-sm font-semibold bg-ochre text-white hover:bg-ochre-dark transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
            >
              {isUploading ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Enviando...
                </>
              ) : (
                <>
                  <Upload className="h-4 w-4" />
                  Enviar
                </>
              )}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
