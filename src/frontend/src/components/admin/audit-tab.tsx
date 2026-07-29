'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import { fetchApi } from '@/lib/api';
import { Table, TableHeader, TableBody, TableRow, TableHead, TableCell, TableSkeleton } from '@/components/ui/table';
import { Pagination } from '@/components/ui/pagination';
import { Dropdown } from '@/components/ui/dropdown';
import { EmptyState } from '@/components/ui/empty-state';

/* ---------- Types ---------- */

interface AuditLog {
  id: string;
  user_id: string;
  user_name: string;
  action: string;
  details: string;
  created_at: string;
}

interface AuditResponse {
  logs: AuditLog[];
  total: number;
}

/* ---------- Action styling ---------- */

const actionStyles: Record<string, string> = {
  login: 'bg-blue-50 text-blue-700 border-blue-200',
  upload: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  query: 'bg-purple-50 text-purple-700 border-purple-200',
  admin: 'bg-ochre/15 text-ochre border-ochre/30',
  error: 'bg-red-50 text-error border-red-200',
};

function ActionBadge({ action }: { action: string }) {
  const styles = actionStyles[action] || 'bg-parchment-muted text-ink-tertiary border-border';
  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${styles}`}>
      {action}
    </span>
  );
}

/* ---------- Relative time ---------- */

function relativeTime(dateStr: string): string {
  const date = new Date(dateStr);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffSec = Math.floor(diffMs / 1000);
  const diffMin = Math.floor(diffSec / 60);
  const diffHour = Math.floor(diffMin / 60);
  const diffDay = Math.floor(diffHour / 24);

  if (diffSec < 60) return 'agora mesmo';
  if (diffMin < 60) return `${diffMin}min atrás`;
  if (diffHour < 24) return `${diffHour}h atrás`;
  if (diffDay < 7) return `${diffDay}d atrás`;
  return date.toLocaleDateString('pt-BR');
}

function formatFullDate(dateStr: string): string {
  return new Date(dateStr).toLocaleString('pt-BR', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  });
}

/* ---------- Action type options ---------- */

const actionOptions = [
  { value: '', label: 'Todas as ações' },
  { value: 'login', label: 'Login' },
  { value: 'upload', label: 'Upload' },
  { value: 'query', label: 'Consulta' },
  { value: 'admin', label: 'Admin' },
  { value: 'error', label: 'Erro' },
];

/* ---------- Main component ---------- */

export function AuditTab() {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [perPage, setPerPage] = useState(50);
  const [loading, setLoading] = useState(true);
  const [userId, setUserId] = useState('');
  const [action, setAction] = useState('');
  const [autoRefresh, setAutoRefresh] = useState(false);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const fetchLogs = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams({
        page: String(page),
        per_page: String(perPage),
      });
      if (userId) params.set('user_id', userId);
      if (action) params.set('action', action);

      const data = await fetchApi<AuditResponse>(`/api/admin/audit?${params.toString()}`);
      setLogs(data.logs);
      setTotal(data.total);
    } catch (err) {
      console.error('Failed to fetch audit logs', err);
    } finally {
      setLoading(false);
    }
  }, [page, perPage, userId, action]);

  useEffect(() => {
    fetchLogs();
  }, [fetchLogs]);

  // Auto-refresh
  useEffect(() => {
    if (autoRefresh) {
      intervalRef.current = setInterval(fetchLogs, 10_000);
    }
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, [autoRefresh, fetchLogs]);

  return (
    <div className="space-y-4">
      {/* Filters */}
      <div className="flex flex-wrap items-end gap-4">
        <div className="w-48">
          <Dropdown
            label="Ação"
            options={actionOptions}
            value={action}
            onChange={(e) => {
              setAction(e.target.value);
              setPage(1);
            }}
          />
        </div>
        <div className="w-48">
          <label className="mb-1 block text-sm font-medium text-ink-secondary">Usuário</label>
          <input
            type="text"
            placeholder="ID do usuário"
            value={userId}
            onChange={(e) => {
              setUserId(e.target.value);
              setPage(1);
            }}
            className="h-10 w-full rounded-lg border border-border px-3 text-sm placeholder:text-ink-tertiary focus:border-tinta focus:outline-none focus:ring-2 focus:ring-tinta/10"
          />
        </div>

        <div className="ml-auto flex items-center gap-3">
          {/* Auto-refresh toggle */}
          <label className="flex cursor-pointer items-center gap-2 text-sm text-ink-secondary">
            <span className={`relative inline-flex h-5 w-9 items-center rounded-full transition-colors ${autoRefresh ? 'bg-carimbo' : 'bg-border'}`}>
              <input
                type="checkbox"
                checked={autoRefresh}
                onChange={(e) => setAutoRefresh(e.target.checked)}
                className="sr-only"
              />
              <span
                className={`inline-block h-3.5 w-3.5 transform rounded-full bg-white shadow transition-transform ${
                  autoRefresh ? 'translate-x-[18px]' : 'translate-x-[3px]'
                }`}
              />
            </span>
            Auto-refresh
          </label>

          <button
            onClick={fetchLogs}
            className="inline-flex items-center gap-2 rounded-lg border border-border px-3 py-2 text-sm font-medium text-ink-secondary transition-colors hover:bg-parchment-muted"
          >
            <svg width="14" height="14" viewBox="0 0 14 14" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M1 1v4h4" />
              <path d="M1 5a6 6 0 1011.46-2.46L11 1" />
            </svg>
            Atualizar
          </button>
        </div>
      </div>

      {/* Table */}
      {loading ? (
        <TableSkeleton columns={4} rows={8} />
      ) : logs.length === 0 ? (
        <EmptyState
          icon={
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
              <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" /><polyline points="14,2 14,8 20,8" /><line x1="16" y1="13" x2="8" y2="13" /><line x1="16" y1="17" x2="8" y2="17" /><polyline points="10,9 9,9 8,9" />
            </svg>
          }
          title="Nenhum registro encontrado"
          description="Ajuste os filtros ou aguarde novas atividades."
        />
      ) : (
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Data/Hora</TableHead>
              <TableHead>Usuário</TableHead>
              <TableHead>Ação</TableHead>
              <TableHead>Detalhes</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {logs.map((log) => (
              <TableRow key={log.id}>
                <TableCell>
                  <span title={formatFullDate(log.created_at)} className="cursor-default whitespace-nowrap">
                    {relativeTime(log.created_at)}
                  </span>
                </TableCell>
                <TableCell className="font-medium text-ink-primary">{log.user_name}</TableCell>
                <TableCell>
                  <ActionBadge action={log.action} />
                </TableCell>
                <TableCell className="max-w-xs truncate">{log.details}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}

      {/* Pagination */}
      {!loading && logs.length > 0 && (
        <Pagination
          currentPage={page}
          totalItems={total}
          perPage={perPage}
          onPageChange={setPage}
          onPerPageChange={(pp) => {
            setPerPage(pp);
            setPage(1);
          }}
          perPageOptions={[20, 50, 100]}
        />
      )}
    </div>
  );
}
