'use client';

import { forwardRef, type HTMLAttributes, type TdHTMLAttributes, type ThHTMLAttributes, useState } from 'react';

/* ---------- Primitive wrappers ---------- */

export const Table = forwardRef<HTMLTableElement, HTMLAttributes<HTMLTableElement> & { striped?: boolean }>(
  ({ className = '', striped, ...props }, ref) => (
    <div className="w-full overflow-x-auto rounded-lg border border-border">
      <table
        ref={ref}
        data-striped={striped || undefined}
        className={`w-full caption-bottom text-sm ${className}`}
        {...props}
      />
    </div>
  )
);
Table.displayName = 'Table';

export const TableHeader = forwardRef<HTMLTableSectionElement, HTMLAttributes<HTMLTableSectionElement>>(
  ({ className = '', ...props }, ref) => (
    <thead ref={ref} className={`bg-parchment-muted ${className}`} {...props} />
  )
);
TableHeader.displayName = 'TableHeader';

export const TableBody = forwardRef<HTMLTableSectionElement, HTMLAttributes<HTMLTableSectionElement>>(
  ({ className = '', ...props }, ref) => (
    <tbody
      ref={ref}
      className={`[&_tr:last-child]:border-0 [&[data-striped]_tr:nth-child(even)]:bg-parchment ${className}`}
      {...props}
    />
  )
);
TableBody.displayName = 'TableBody';

export const TableRow = forwardRef<HTMLTableRowElement, HTMLAttributes<HTMLTableRowElement>>(
  ({ className = '', ...props }, ref) => (
    <tr
      ref={ref}
      className={`border-b border-border transition-colors hover:bg-parchment ${className}`}
      {...props}
    />
  )
);
TableRow.displayName = 'TableRow';

interface TableHeadProps extends ThHTMLAttributes<HTMLTableCellElement> {
  sortable?: boolean;
  sortDirection?: 'asc' | 'desc' | null;
  onSort?: () => void;
}

export const TableHead = forwardRef<HTMLTableCellElement, TableHeadProps>(
  ({ className = '', sortable, sortDirection, onSort, children, ...props }, ref) => (
    <th
      ref={ref}
      className={`h-10 px-4 text-left align-middle text-xs font-semibold uppercase tracking-wider text-ink-tertiary ${
        sortable ? 'cursor-pointer select-none hover:text-ink-secondary' : ''
      } ${className}`}
      onClick={sortable ? onSort : undefined}
      {...props}
    >
      <span className="inline-flex items-center gap-1">
        {children}
        {sortable && (
          <span className="text-[10px]">
            {sortDirection === 'asc' ? '▲' : sortDirection === 'desc' ? '▼' : '▲▼'}
          </span>
        )}
      </span>
    </th>
  )
);
TableHead.displayName = 'TableHead';

export const TableCell = forwardRef<HTMLTableCellElement, TdHTMLAttributes<HTMLTableCellElement>>(
  ({ className = '', ...props }, ref) => (
    <td ref={ref} className={`px-4 py-3 align-middle text-sm text-ink-secondary ${className}`} {...props} />
  )
);
TableCell.displayName = 'TableCell';

/* ---------- Skeleton loader ---------- */

interface TableSkeletonProps {
  columns: number;
  rows?: number;
}

export function TableSkeleton({ columns, rows = 5 }: TableSkeletonProps) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          {Array.from({ length: columns }).map((_, i) => (
            <TableHead key={i}>
              <div className="h-3 w-20 animate-pulse rounded bg-border" />
            </TableHead>
          ))}
        </TableRow>
      </TableHeader>
      <TableBody>
        {Array.from({ length: rows }).map((_, r) => (
          <TableRow key={r}>
            {Array.from({ length: columns }).map((_, c) => (
              <TableCell key={c}>
                <div className="h-4 w-full max-w-[120px] animate-pulse rounded bg-border" />
              </TableCell>
            ))}
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}

/* ---------- Sort hook helper ---------- */

export type SortDirection = 'asc' | 'desc' | null;

export function useTableSort<K extends string>(initialKey?: K) {
  const [sortKey, setSortKey] = useState<K | null>(initialKey ?? null);
  const [sortDirection, setSortDirection] = useState<SortDirection>(null);

  function toggle(key: K) {
    if (sortKey === key) {
      setSortDirection((prev) => (prev === 'asc' ? 'desc' : prev === 'desc' ? null : 'asc'));
      if (sortDirection === 'desc') setSortKey(null);
    } else {
      setSortKey(key);
      setSortDirection('asc');
    }
  }

  return { sortKey, sortDirection, toggle };
}
