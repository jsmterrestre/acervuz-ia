"use client";

import { Search, X, SlidersHorizontal } from "lucide-react";
import { type DocumentFilters } from "@/hooks/use-documents";

const DOC_TYPES = [
  { value: "", label: "Todos os tipos" },
  { value: "Contrato", label: "Contrato" },
  { value: "Petição", label: "Petição" },
  { value: "Parecer", label: "Parecer" },
  { value: "Documento Interno", label: "Documento Interno" },
  { value: "Jurisprudência", label: "Jurisprudência" },
  { value: "Outro", label: "Outro" },
];

const STATUS_OPTIONS = [
  { value: "", label: "Todos os status" },
  { value: "indexed", label: "Indexado" },
  { value: "processing", label: "Processando" },
  { value: "pending", label: "Pendente" },
  { value: "error", label: "Erro" },
];

interface FiltersBarProps {
  filters: DocumentFilters;
  activeFilterCount: number;
  onFilterChange: (key: keyof DocumentFilters, value: string) => void;
  onClearFilters: () => void;
}

export function FiltersBar({
  filters,
  activeFilterCount,
  onFilterChange,
  onClearFilters,
}: FiltersBarProps) {
  const activeChips: { key: keyof DocumentFilters; label: string; value: string }[] = [];

  if (filters.client_name) {
    activeChips.push({ key: "client_name", label: "Cliente", value: filters.client_name });
  }
  if (filters.case_number) {
    activeChips.push({ key: "case_number", label: "Caso", value: filters.case_number });
  }
  if (filters.doc_type) {
    activeChips.push({ key: "doc_type", label: "Tipo", value: filters.doc_type });
  }
  if (filters.status) {
    const statusLabel = STATUS_OPTIONS.find((s) => s.value === filters.status)?.label ?? filters.status;
    activeChips.push({ key: "status", label: "Status", value: statusLabel });
  }

  return (
    <div className="space-y-3">
      {/* Search + Filters Row */}
      <div className="flex flex-col sm:flex-row gap-3">
        {/* Search */}
        <div className="relative flex-1 min-w-0">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-ink-tertiary" />
          <input
            type="text"
            placeholder="Buscar documentos..."
            value={filters.q}
            onChange={(e) => onFilterChange("q", e.target.value)}
            className="w-full pl-10 pr-4 py-2.5 rounded-lg border border-border bg-white text-sm text-ink-primary placeholder:text-ink-tertiary focus:outline-none focus:ring-2 focus:ring-ochre/30 focus:border-ochre transition-colors"
          />
          {filters.q && (
            <button
              onClick={() => onFilterChange("q", "")}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-ink-tertiary hover:text-ink-primary"
            >
              <X className="h-4 w-4" />
            </button>
          )}
        </div>

        {/* Filter Dropdowns */}
        <div className="flex gap-2 flex-wrap">
          <input
            type="text"
            placeholder="Cliente"
            value={filters.client_name}
            onChange={(e) => onFilterChange("client_name", e.target.value)}
            className="w-36 px-3 py-2.5 rounded-lg border border-border bg-white text-sm text-ink-primary placeholder:text-ink-tertiary focus:outline-none focus:ring-2 focus:ring-ochre/30 focus:border-ochre transition-colors"
          />

          <input
            type="text"
            placeholder="Nº do Caso"
            value={filters.case_number}
            onChange={(e) => onFilterChange("case_number", e.target.value)}
            className="w-36 px-3 py-2.5 rounded-lg border border-border bg-white text-sm text-ink-primary placeholder:text-ink-tertiary focus:outline-none focus:ring-2 focus:ring-ochre/30 focus:border-ochre transition-colors"
          />

          <select
            value={filters.doc_type}
            onChange={(e) => onFilterChange("doc_type", e.target.value)}
            className="w-44 px-3 py-2.5 rounded-lg border border-border bg-white text-sm text-ink-primary focus:outline-none focus:ring-2 focus:ring-ochre/30 focus:border-ochre transition-colors"
          >
            {DOC_TYPES.map((t) => (
              <option key={t.value} value={t.value}>
                {t.label}
              </option>
            ))}
          </select>

          <select
            value={filters.status}
            onChange={(e) => onFilterChange("status", e.target.value)}
            className="w-44 px-3 py-2.5 rounded-lg border border-border bg-white text-sm text-ink-primary focus:outline-none focus:ring-2 focus:ring-ochre/30 focus:border-ochre transition-colors"
          >
            {STATUS_OPTIONS.map((s) => (
              <option key={s.value} value={s.value}>
                {s.label}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Active Filters Chips */}
      {activeChips.length > 0 && (
        <div className="flex items-center gap-2 flex-wrap">
          <SlidersHorizontal className="h-4 w-4 text-ink-tertiary" />
          <span className="text-xs text-ink-tertiary font-medium">
            {activeFilterCount} filtro{activeFilterCount !== 1 ? "s" : ""} ativo{activeFilterCount !== 1 ? "s" : ""}:
          </span>
          {activeChips.map((chip) => (
            <span
              key={chip.key}
              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-parchment-muted text-xs text-ink-secondary font-medium"
            >
              <span className="text-ink-tertiary">{chip.label}:</span>
              {chip.value}
              <button
                onClick={() => onFilterChange(chip.key, "")}
                className="ml-0.5 hover:text-selo transition-colors"
              >
                <X className="h-3 w-3" />
              </button>
            </span>
          ))}
          <button
            onClick={onClearFilters}
            className="text-xs text-ochre hover:text-tinta font-medium transition-colors"
          >
            Limpar filtros
          </button>
        </div>
      )}
    </div>
  );
}
