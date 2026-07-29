"use client";

import { useState, useCallback } from "react";
import {
  Upload,
  LayoutGrid,
  List,
  ChevronLeft,
  ChevronRight,
  FileText,
  Loader2,
} from "lucide-react";
import { useDocuments, type DocumentItem } from "@/hooks/use-documents";
import { FiltersBar } from "@/components/documents/filters-bar";
import { DocumentCard } from "@/components/documents/document-card";
import { DocumentRow } from "@/components/documents/document-row";
import { UploadModal } from "@/components/documents/upload-modal";
import { DocumentDetail } from "@/components/documents/document-detail";

export default function DocumentsPage() {
  const {
    documents,
    total,
    page,
    totalPages,
    filters,
    viewMode,
    setViewMode,
    isLoading,
    error,
    activeFilterCount,
    loadDocuments,
    uploadFile,
    updateMetadata,
    deleteDocument,
    setFilter,
    clearFilters,
    goToPage,
    nextPage,
    prevPage,
  } = useDocuments();

  const [uploadOpen, setUploadOpen] = useState(false);
  const [selectedDoc, setSelectedDoc] = useState<DocumentItem | null>(null);
  const [detailOpen, setDetailOpen] = useState(false);

  const handleDocClick = useCallback((doc: DocumentItem) => {
    setSelectedDoc(doc);
    setDetailOpen(true);
  }, []);

  const handleUploadComplete = useCallback(() => {
    loadDocuments();
  }, [loadDocuments]);

  const handleDetailClose = useCallback(() => {
    setDetailOpen(false);
    setSelectedDoc(null);
  }, []);

  return (
    <div className="min-h-screen bg-parchment">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
          <div>
            <h1 className="text-2xl font-bold text-tinta">Documentos</h1>
            <p className="text-sm text-ink-tertiary mt-1">
              {total > 0
                ? `${total} documento${total !== 1 ? "s" : ""} no acervo`
                : "Gerencie os documentos do seu acervo"}
            </p>
          </div>
          <div className="flex items-center gap-3">
            {/* View Toggle */}
            <div className="flex rounded-lg border border-border bg-white overflow-hidden">
              <button
                onClick={() => setViewMode("grid")}
                className={`p-2 transition-colors ${
                  viewMode === "grid"
                    ? "bg-tinta text-white"
                    : "text-ink-tertiary hover:bg-parchment-muted"
                }`}
                title="Visualização em grade"
              >
                <LayoutGrid className="h-4 w-4" />
              </button>
              <button
                onClick={() => setViewMode("list")}
                className={`p-2 transition-colors ${
                  viewMode === "list"
                    ? "bg-tinta text-white"
                    : "text-ink-tertiary hover:bg-parchment-muted"
                }`}
                title="Visualização em lista"
              >
                <List className="h-4 w-4" />
              </button>
            </div>

            {/* Upload Button */}
            <button
              onClick={() => setUploadOpen(true)}
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg text-sm font-semibold bg-ochre text-white hover:bg-ochre-dark shadow-sm hover:shadow transition-all"
            >
              <Upload className="h-4 w-4" />
              Upload
            </button>
          </div>
        </div>

        {/* Filters */}
        <div className="mb-6">
          <FiltersBar
            filters={filters}
            activeFilterCount={activeFilterCount}
            onFilterChange={setFilter}
            onClearFilters={clearFilters}
          />
        </div>

        {/* Content */}
        {isLoading && documents.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-24">
            <Loader2 className="h-8 w-8 text-ochre animate-spin mb-4" />
            <p className="text-sm text-ink-tertiary">Carregando documentos...</p>
          </div>
        ) : error ? (
          <div className="flex flex-col items-center justify-center py-24">
            <div className="p-4 rounded-full bg-selo/10 mb-4">
              <FileText className="h-8 w-8 text-selo" />
            </div>
            <p className="text-sm text-selo font-medium mb-2">Erro ao carregar documentos</p>
            <p className="text-xs text-ink-tertiary mb-4">{error}</p>
            <button
              onClick={() => loadDocuments()}
              className="text-sm text-ochre hover:text-tinta font-medium transition-colors"
            >
              Tentar novamente
            </button>
          </div>
        ) : documents.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-24">
            <div className="p-4 rounded-full bg-parchment-muted mb-4">
              <FileText className="h-10 w-10 text-ink-tertiary" />
            </div>
            <h3 className="text-base font-semibold text-tinta mb-1">
              {activeFilterCount > 0 ? "Nenhum documento encontrado" : "Nenhum documento ainda"}
            </h3>
            <p className="text-sm text-ink-tertiary mb-4">
              {activeFilterCount > 0
                ? "Tente ajustar os filtros de busca."
                : "Comece enviando seu primeiro documento."}
            </p>
            {activeFilterCount > 0 ? (
              <button
                onClick={clearFilters}
                className="text-sm text-ochre hover:text-tinta font-medium transition-colors"
              >
                Limpar filtros
              </button>
            ) : (
              <button
                onClick={() => setUploadOpen(true)}
                className="inline-flex items-center gap-2 px-4 py-2.5 rounded-lg text-sm font-semibold bg-ochre text-white hover:bg-ochre-dark transition-colors"
              >
                <Upload className="h-4 w-4" />
                Enviar documento
              </button>
            )}
          </div>
        ) : viewMode === "grid" ? (
          /* Grid View */
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {documents.map((doc) => (
              <DocumentCard key={doc.id} document={doc} onClick={handleDocClick} />
            ))}
          </div>
        ) : (
          /* List View */
          <div className="bg-white rounded-xl border border-border overflow-hidden">
            <table className="w-full">
              <thead>
                <tr className="border-b border-border bg-parchment">
                  <th className="text-left py-3 px-4 text-xs font-semibold text-ink-tertiary uppercase tracking-wider">
                    Documento
                  </th>
                  <th className="text-left py-3 px-4 text-xs font-semibold text-ink-tertiary uppercase tracking-wider">
                    Cliente
                  </th>
                  <th className="text-left py-3 px-4 text-xs font-semibold text-ink-tertiary uppercase tracking-wider">
                    Caso
                  </th>
                  <th className="text-left py-3 px-4 text-xs font-semibold text-ink-tertiary uppercase tracking-wider">
                    Tipo
                  </th>
                  <th className="text-left py-3 px-4 text-xs font-semibold text-ink-tertiary uppercase tracking-wider">
                    Status
                  </th>
                  <th className="text-left py-3 px-4 text-xs font-semibold text-ink-tertiary uppercase tracking-wider">
                    Tamanho
                  </th>
                  <th className="text-left py-3 px-4 text-xs font-semibold text-ink-tertiary uppercase tracking-wider">
                    Data
                  </th>
                  <th className="text-left py-3 px-4 text-xs font-semibold text-ink-tertiary uppercase tracking-wider">
                    Trechos
                  </th>
                </tr>
              </thead>
              <tbody>
                {documents.map((doc) => (
                  <DocumentRow key={doc.id} document={doc} onClick={handleDocClick} />
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Pagination */}
        {totalPages > 1 && (
          <div className="flex items-center justify-between mt-6 pt-4 border-t border-border">
            <p className="text-sm text-ink-tertiary">
              Página {page} de {totalPages} ({total} documento{total !== 1 ? "s" : ""})
            </p>
            <div className="flex items-center gap-1">
              <button
                onClick={prevPage}
                disabled={page <= 1}
                className="p-2 rounded-lg text-ink-tertiary hover:bg-parchment-muted hover:text-ink-primary transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
              >
                <ChevronLeft className="h-4 w-4" />
              </button>

              {Array.from({ length: Math.min(totalPages, 7) }, (_, i) => {
                let pageNum: number;
                if (totalPages <= 7) {
                  pageNum = i + 1;
                } else if (page <= 4) {
                  pageNum = i + 1;
                } else if (page >= totalPages - 3) {
                  pageNum = totalPages - 6 + i;
                } else {
                  pageNum = page - 3 + i;
                }
                return (
                  <button
                    key={pageNum}
                    onClick={() => goToPage(pageNum)}
                    className={`min-w-[36px] h-9 rounded-lg text-sm font-medium transition-colors ${
                      page === pageNum
                        ? "bg-tinta text-white"
                        : "text-ink-tertiary hover:bg-parchment-muted hover:text-ink-primary"
                    }`}
                  >
                    {pageNum}
                  </button>
                );
              })}

              <button
                onClick={nextPage}
                disabled={page >= totalPages}
                className="p-2 rounded-lg text-ink-tertiary hover:bg-parchment-muted hover:text-ink-primary transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
              >
                <ChevronRight className="h-4 w-4" />
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Upload Modal */}
      <UploadModal
        open={uploadOpen}
        onClose={() => setUploadOpen(false)}
        onUpload={uploadFile}
        onComplete={handleUploadComplete}
      />

      {/* Document Detail Panel */}
      <DocumentDetail
        document={selectedDoc}
        open={detailOpen}
        onClose={handleDetailClose}
        onUpdateMetadata={updateMetadata}
        onDelete={deleteDocument}
        onRefresh={() => loadDocuments()}
      />
    </div>
  );
}
