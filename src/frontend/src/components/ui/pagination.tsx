'use client';

interface PaginationProps {
  currentPage: number;
  totalItems: number;
  perPage: number;
  onPageChange: (page: number) => void;
  onPerPageChange?: (perPage: number) => void;
  perPageOptions?: number[];
}

export function Pagination({
  currentPage,
  totalItems,
  perPage,
  onPageChange,
  onPerPageChange,
  perPageOptions = [10, 20, 50],
}: PaginationProps) {
  const totalPages = Math.max(1, Math.ceil(totalItems / perPage));
  const start = Math.min((currentPage - 1) * perPage + 1, totalItems);
  const end = Math.min(currentPage * perPage, totalItems);

  function getVisiblePages(): (number | '...')[] {
    if (totalPages <= 7) return Array.from({ length: totalPages }, (_, i) => i + 1);

    const pages: (number | '...')[] = [1];

    if (currentPage > 3) pages.push('...');

    const rangeStart = Math.max(2, currentPage - 1);
    const rangeEnd = Math.min(totalPages - 1, currentPage + 1);

    for (let i = rangeStart; i <= rangeEnd; i++) pages.push(i);

    if (currentPage < totalPages - 2) pages.push('...');
    pages.push(totalPages);

    return pages;
  }

  return (
    <div className="flex flex-col items-center justify-between gap-3 sm:flex-row">
      {/* Results text */}
      <p className="text-sm text-ink-tertiary">
        Mostrando <span className="font-medium text-ink-secondary">{start}</span> a{' '}
        <span className="font-medium text-ink-secondary">{end}</span> de{' '}
        <span className="font-medium text-ink-secondary">{totalItems}</span> resultados
      </p>

      <div className="flex items-center gap-4">
        {/* Per-page selector */}
        {onPerPageChange && (
          <select
            value={perPage}
            onChange={(e) => onPerPageChange(Number(e.target.value))}
            className="h-8 rounded-md border border-border bg-white px-2 text-xs text-ink-secondary focus:outline-none focus:ring-2 focus:ring-tinta/10"
          >
            {perPageOptions.map((opt) => (
              <option key={opt} value={opt}>
                {opt} / pág.
              </option>
            ))}
          </select>
        )}

        {/* Page navigation */}
        <nav className="flex items-center gap-1" aria-label="Paginação">
          <button
            onClick={() => onPageChange(currentPage - 1)}
            disabled={currentPage <= 1}
            className="flex h-8 w-8 items-center justify-center rounded-md text-sm text-ink-tertiary transition-colors hover:bg-parchment-muted disabled:cursor-not-allowed disabled:opacity-40"
            aria-label="Página anterior"
          >
            <svg width="14" height="14" viewBox="0 0 14 14" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M9 3L5 7l4 4" />
            </svg>
          </button>

          {getVisiblePages().map((page, idx) =>
            page === '...' ? (
              <span key={`dots-${idx}`} className="flex h-8 w-8 items-center justify-center text-xs text-ink-tertiary">
                ...
              </span>
            ) : (
              <button
                key={page}
                onClick={() => onPageChange(page)}
                className={`flex h-8 w-8 items-center justify-center rounded-md text-sm font-medium transition-colors ${
                  page === currentPage
                    ? 'bg-tinta text-white'
                    : 'text-ink-secondary hover:bg-parchment-muted'
                }`}
                aria-current={page === currentPage ? 'page' : undefined}
              >
                {page}
              </button>
            )
          )}

          <button
            onClick={() => onPageChange(currentPage + 1)}
            disabled={currentPage >= totalPages}
            className="flex h-8 w-8 items-center justify-center rounded-md text-sm text-ink-tertiary transition-colors hover:bg-parchment-muted disabled:cursor-not-allowed disabled:opacity-40"
            aria-label="Próxima página"
          >
            <svg width="14" height="14" viewBox="0 0 14 14" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M5 3l4 4-4 4" />
            </svg>
          </button>
        </nav>
      </div>
    </div>
  );
}
