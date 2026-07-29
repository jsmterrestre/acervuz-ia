"use client";

import { Layers } from "lucide-react";
import { type DocumentItem } from "@/hooks/use-documents";
import { getFileIcon, getStatusBadge, formatFileSize, formatDate } from "./document-card";

interface DocumentRowProps {
  document: DocumentItem;
  onClick: (doc: DocumentItem) => void;
}

export function DocumentRow({ document, onClick }: DocumentRowProps) {
  return (
    <tr
      onClick={() => onClick(document)}
      className="group cursor-pointer hover:bg-parchment transition-colors border-b border-border last:border-b-0"
    >
      {/* Icon + Name */}
      <td className="py-3 px-4">
        <div className="flex items-center gap-3">
          <div className="flex-shrink-0 p-1.5 rounded-lg bg-parchment group-hover:bg-white">
            {getFileIcon(document.mime_type)}
          </div>
          <span
            className="text-sm font-medium text-ink-primary truncate max-w-[240px]"
            title={document.filename}
          >
            {document.filename}
          </span>
        </div>
      </td>

      {/* Cliente */}
      <td className="py-3 px-4">
        {document.client_name ? (
          <span className="text-sm text-ink-secondary truncate max-w-[120px] block">
            {document.client_name}
          </span>
        ) : (
          <span className="text-sm text-ink-tertiary">--</span>
        )}
      </td>

      {/* Caso */}
      <td className="py-3 px-4">
        {document.case_number ? (
          <span className="text-sm text-ink-secondary truncate max-w-[100px] block">
            {document.case_number}
          </span>
        ) : (
          <span className="text-sm text-ink-tertiary">--</span>
        )}
      </td>

      {/* Tipo */}
      <td className="py-3 px-4">
        {document.doc_type ? (
          <span className="text-xs font-medium px-2 py-0.5 rounded bg-parchment-muted text-ink-tertiary">
            {document.doc_type}
          </span>
        ) : (
          <span className="text-sm text-ink-tertiary">--</span>
        )}
      </td>

      {/* Status */}
      <td className="py-3 px-4">{getStatusBadge(document.status)}</td>

      {/* Tamanho */}
      <td className="py-3 px-4">
        <span className="text-sm text-ink-tertiary">{formatFileSize(document.size)}</span>
      </td>

      {/* Data */}
      <td className="py-3 px-4">
        <span className="text-sm text-ink-tertiary">{formatDate(document.created_at)}</span>
      </td>

      {/* Chunks */}
      <td className="py-3 px-4">
        {document.status === "indexed" && document.chunk_count > 0 ? (
          <span className="inline-flex items-center gap-1 text-sm text-ink-tertiary">
            <Layers className="h-3.5 w-3.5" />
            {document.chunk_count}
          </span>
        ) : (
          <span className="text-sm text-ink-tertiary">--</span>
        )}
      </td>
    </tr>
  );
}
