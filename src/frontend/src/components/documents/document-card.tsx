"use client";

import { FileText, FileType2, FileCode, File, Layers } from "lucide-react";
import { type DocumentItem } from "@/hooks/use-documents";

interface DocumentCardProps {
  document: DocumentItem;
  onClick: (doc: DocumentItem) => void;
}

function getFileIcon(mimeType: string) {
  if (mimeType.includes("pdf")) {
    return <FileText className="h-8 w-8 text-selo" />;
  }
  if (mimeType.includes("word") || mimeType.includes("docx")) {
    return <FileType2 className="h-8 w-8 text-[#2563EB]" />;
  }
  if (mimeType.includes("html")) {
    return <FileCode className="h-8 w-8 text-[#EA580C]" />;
  }
  return <File className="h-8 w-8 text-ink-tertiary" />;
}

function getStatusBadge(status: DocumentItem["status"]) {
  switch (status) {
    case "indexed":
      return (
        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-carimbo/10 text-carimbo">
          <span className="h-1.5 w-1.5 rounded-full bg-carimbo" />
          Indexado
        </span>
      );
    case "processing":
      return (
        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-warning/10 text-warning">
          <span className="h-1.5 w-1.5 rounded-full bg-warning animate-pulse" />
          Processando
        </span>
      );
    case "error":
      return (
        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-selo/10 text-selo">
          <span className="h-1.5 w-1.5 rounded-full bg-selo" />
          Erro
        </span>
      );
    case "pending":
    default:
      return (
        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-ink-tertiary/10 text-ink-tertiary">
          <span className="h-1.5 w-1.5 rounded-full bg-ink-tertiary" />
          Pendente
        </span>
      );
  }
}

function formatFileSize(bytes: number) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function formatDate(dateStr: string) {
  return new Date(dateStr).toLocaleDateString("pt-BR", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });
}

export function DocumentCard({ document, onClick }: DocumentCardProps) {
  return (
    <div
      onClick={() => onClick(document)}
      className="group relative bg-white rounded-xl border border-border p-5 cursor-pointer hover:shadow-md hover:border-ochre/40 transition-all duration-200"
    >
      {/* Hover Overlay */}
      <div className="absolute inset-0 rounded-xl bg-tinta/80 opacity-0 group-hover:opacity-100 transition-opacity duration-200 flex items-center justify-center z-10">
        <span className="text-white text-sm font-medium px-4 py-2 rounded-lg bg-white/10 backdrop-blur-sm border border-white/20">
          Ver detalhes
        </span>
      </div>

      {/* File Icon + Status */}
      <div className="flex items-start justify-between mb-3">
        <div className="p-2 rounded-lg bg-parchment">
          {getFileIcon(document.mime_type)}
        </div>
        {getStatusBadge(document.status)}
      </div>

      {/* Filename */}
      <h3 className="text-sm font-semibold text-ink-primary truncate mb-2" title={document.filename}>
        {document.filename}
      </h3>

      {/* Metadata Chips */}
      <div className="flex flex-wrap gap-1.5 mb-3">
        {document.client_name && (
          <span className="inline-flex px-2 py-0.5 rounded text-[10px] font-medium bg-blue-50 text-blue-700 max-w-[120px] truncate">
            {document.client_name}
          </span>
        )}
        {document.case_number && (
          <span className="inline-flex px-2 py-0.5 rounded text-[10px] font-medium bg-purple-50 text-purple-700 max-w-[120px] truncate">
            {document.case_number}
          </span>
        )}
        {document.doc_type && (
          <span className="inline-flex px-2 py-0.5 rounded text-[10px] font-medium bg-parchment-muted text-ink-tertiary max-w-[120px] truncate">
            {document.doc_type}
          </span>
        )}
      </div>

      {/* Footer */}
      <div className="flex items-center justify-between text-xs text-ink-tertiary pt-2 border-t border-parchment-muted">
        <span>{formatFileSize(document.size)}</span>
        <span>{formatDate(document.created_at)}</span>
        {document.status === "indexed" && document.chunk_count > 0 && (
          <span className="inline-flex items-center gap-1">
            <Layers className="h-3 w-3" />
            {document.chunk_count}
          </span>
        )}
      </div>
    </div>
  );
}

export { getFileIcon, getStatusBadge, formatFileSize, formatDate };
