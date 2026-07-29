"use client";

import { useState, useCallback, useRef, useEffect } from "react";
import { fetchApi } from "@/lib/api";

export interface DocumentItem {
  id: string;
  filename: string;
  file_hash: string;
  size: number;
  mime_type: string;
  status: "pending" | "processing" | "indexed" | "error";
  uploaded_by: string;
  client_name: string;
  case_number: string;
  doc_type: string;
  tags: string[];
  chunk_count: number;
  created_at: string;
  indexed_at: string | null;
  error_message?: string;
}

export interface DocumentFilters {
  q: string;
  client_name: string;
  case_number: string;
  doc_type: string;
  status: string;
}

export type ViewMode = "grid" | "list";

const DEFAULT_FILTERS: DocumentFilters = {
  q: "",
  client_name: "",
  case_number: "",
  doc_type: "",
  status: "",
};

export function useDocuments() {
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [perPage] = useState(20);
  const [filters, setFiltersState] = useState<DocumentFilters>(DEFAULT_FILTERS);
  const [viewMode, setViewMode] = useState<ViewMode>("grid");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const abortRef = useRef<AbortController | null>(null);

  const loadDocuments = useCallback(
    async (p?: number, f?: DocumentFilters) => {
      const currentPage = p ?? page;
      const currentFilters = f ?? filters;

      if (abortRef.current) {
        abortRef.current.abort();
      }
      abortRef.current = new AbortController();

      setIsLoading(true);
      setError(null);

      try {
        const params = new URLSearchParams();
        params.set("page", String(currentPage));
        params.set("per_page", String(perPage));

        if (currentFilters.q) params.set("q", currentFilters.q);
        if (currentFilters.client_name) params.set("client_name", currentFilters.client_name);
        if (currentFilters.case_number) params.set("case_number", currentFilters.case_number);
        if (currentFilters.doc_type) params.set("doc_type", currentFilters.doc_type);
        if (currentFilters.status) params.set("status", currentFilters.status);

        const queryString = params.toString();
        const data = await fetchApi<{
          documents: DocumentItem[];
          total: number;
          page: number;
          per_page: number;
        }>(`/api/documents${queryString ? `?${queryString}` : ""}`);
        setDocuments(data.documents);
        setTotal(data.total);
      } catch (err: unknown) {
        if (err instanceof DOMException && err.name === "AbortError") return;
        setError(err instanceof Error ? err.message : "Erro ao carregar documentos");
      } finally {
        setIsLoading(false);
      }
    },
    [page, filters, perPage]
  );

  const uploadFile = useCallback(
    async (
      file: File,
      metadata: {
        client_name: string;
        case_number: string;
        doc_type: string;
        tags: string[];
      }
    ) => {
      const formData = new FormData();
      formData.append("file", file);

      const params = new URLSearchParams();
      if (metadata.client_name) params.set("client_name", metadata.client_name);
      if (metadata.case_number) params.set("case_number", metadata.case_number);
      if (metadata.doc_type) params.set("doc_type", metadata.doc_type);
      if (metadata.tags.length > 0) {
        params.set("tags", metadata.tags.join(","));
      }

      const queryString = params.toString();
      const endpoint = `/api/documents/upload${queryString ? `?${queryString}` : ""}`;

      const result = await fetchApi(endpoint, {
        method: "POST",
        body: formData,
      });
      return result;
    },
    []
  );

  const updateMetadata = useCallback(
    async (
      docId: string,
      metadata: {
        client_name?: string;
        case_number?: string;
        doc_type?: string;
        tags?: string[];
      }
    ) => {
      const result = await fetchApi(`/api/documents/${docId}/metadata`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(metadata),
      });
      return result;
    },
    []
  );

  const deleteDocument = useCallback(async (docId: string) => {
    await fetchApi(`/api/documents/${docId}`, { method: "DELETE" });
  }, []);

  const getDocument = useCallback(async (docId: string): Promise<DocumentItem> => {
    return fetchApi(`/api/documents/${docId}`);
  }, []);

  const setFilter = useCallback(
    (key: keyof DocumentFilters, value: string) => {
      const newFilters = { ...filters, [key]: value };
      setFiltersState(newFilters);
      setPage(1);
      loadDocuments(1, newFilters);
    },
    [filters, loadDocuments]
  );

  const clearFilters = useCallback(() => {
    setFiltersState(DEFAULT_FILTERS);
    setPage(1);
    loadDocuments(1, DEFAULT_FILTERS);
  }, [loadDocuments]);

  const goToPage = useCallback(
    (p: number) => {
      setPage(p);
      loadDocuments(p);
    },
    [loadDocuments]
  );

  const nextPage = useCallback(() => {
    const maxPage = Math.ceil(total / perPage);
    if (page < maxPage) goToPage(page + 1);
  }, [page, total, perPage, goToPage]);

  const prevPage = useCallback(() => {
    if (page > 1) goToPage(page - 1);
  }, [page, goToPage]);

  const totalPages = Math.ceil(total / perPage);

  const activeFilterCount = Object.entries(filters).filter(
    ([key, val]) => key !== "q" && val !== ""
  ).length;

  useEffect(() => {
    loadDocuments();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return {
    documents,
    total,
    page,
    perPage,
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
    getDocument,
    setFilter,
    clearFilters,
    goToPage,
    nextPage,
    prevPage,
  };
}
