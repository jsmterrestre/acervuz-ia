'use client';

import { useCallback, useEffect, useState } from 'react';
import { fetchApi } from '@/lib/api';
import { StatusDot } from '@/components/ui/status-dot';
import { Spinner } from '@/components/ui/loading';

/* ---------- Types ---------- */

interface SystemStatus {
  status: string;
  opensearch_connected: boolean;
  llm_available: boolean;
  total_documents: number;
  indexed_documents: number;
  pending_documents: number;
  storage_used_mb: number;
  last_indexing_at: string | null;
}

interface HealthResponse {
  status: string;
  service: string;
  version: string;
}

/* ---------- Helpers ---------- */

function overallColor(status: string): 'green' | 'yellow' | 'red' {
  if (status === 'healthy') return 'green';
  if (status === 'degraded') return 'yellow';
  return 'red';
}

function overallLabel(status: string): string {
  if (status === 'healthy') return 'Saudável';
  if (status === 'degraded') return 'Degradado';
  return 'Indisponível';
}

function formatDate(dateStr: string | null): string {
  if (!dateStr) return 'Nunca';
  return new Date(dateStr).toLocaleString('pt-BR', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

/* ---------- Card component ---------- */

function StatCard({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="rounded-lg border border-border bg-white p-5">
      <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-ink-tertiary">{label}</p>
      {children}
    </div>
  );
}

/* ---------- Main component ---------- */

export function SystemTab() {
  const [status, setStatus] = useState<SystemStatus | null>(null);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchStatus = useCallback(async () => {
    setLoading(true);
    try {
      const [statusData, healthData] = await Promise.all([
        fetchApi<SystemStatus>('/api/admin/status'),
        fetchApi<HealthResponse>('/api/health', { skipAuth: true }),
      ]);
      setStatus(statusData);
      setHealth(healthData);
    } catch (err) {
      console.error('Failed to fetch system status', err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchStatus();
  }, [fetchStatus]);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Spinner size="lg" />
      </div>
    );
  }

  if (!status) {
    return (
      <div className="rounded-lg border border-red-200 bg-red-50 p-6 text-center">
        <p className="text-sm font-medium text-error">Não foi possível carregar o status do sistema.</p>
        <button
          onClick={fetchStatus}
          className="mt-3 rounded-lg bg-tinta px-4 py-2 text-sm font-medium text-white hover:bg-tinta-light"
        >
          Tentar novamente
        </button>
      </div>
    );
  }

  const indexedPct = status.total_documents > 0 ? Math.round((status.indexed_documents / status.total_documents) * 100) : 0;
  const pendingPct = status.total_documents > 0 ? Math.round((status.pending_documents / status.total_documents) * 100) : 0;
  const errorDocs = Math.max(0, status.total_documents - status.indexed_documents - status.pending_documents);

  return (
    <div className="space-y-6">
      {/* Refresh button */}
      <div className="flex justify-end">
        <button
          onClick={fetchStatus}
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-lg border border-border px-4 py-2 text-sm font-medium text-ink-secondary transition-colors hover:bg-parchment-muted disabled:opacity-50"
        >
          <svg width="14" height="14" viewBox="0 0 14 14" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M1 1v4h4" />
            <path d="M1 5a6 6 0 1011.46-2.46L11 1" />
          </svg>
          Verificar status
        </button>
      </div>

      {/* Status cards row */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Status geral">
          <StatusDot color={overallColor(status.status)} label={overallLabel(status.status)} size="md" />
        </StatCard>

        <StatCard label="OpenSearch">
          <StatusDot
            color={status.opensearch_connected ? 'green' : 'red'}
            label={status.opensearch_connected ? 'Conectado' : 'Desconectado'}
            pulse={status.opensearch_connected}
          />
        </StatCard>

        <StatCard label="LLM">
          <StatusDot
            color={status.llm_available ? 'green' : 'red'}
            label={status.llm_available ? 'Disponível' : 'Indisponível'}
            pulse={status.llm_available}
          />
        </StatCard>

        <StatCard label="Armazenamento">
          <p className="text-lg font-bold text-ink-primary">{status.storage_used_mb.toLocaleString('pt-BR')} MB</p>
          <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-parchment-muted">
            <div
              className="h-full rounded-full bg-tinta transition-all"
              style={{ width: `${Math.min(100, status.storage_used_mb / 10)}%` }}
            />
          </div>
        </StatCard>
      </div>

      {/* Documents section */}
      <div className="rounded-lg border border-border bg-white p-6">
        <h3 className="mb-4 text-sm font-semibold uppercase tracking-wider text-ink-tertiary">Documentos</h3>

        <div className="grid gap-6 sm:grid-cols-3">
          {/* Total */}
          <div>
            <p className="text-3xl font-bold text-ink-primary">{status.total_documents.toLocaleString('pt-BR')}</p>
            <p className="mt-1 text-sm text-ink-tertiary">Total de documentos</p>
          </div>

          {/* Breakdown */}
          <div className="space-y-3">
            <div className="flex items-center justify-between text-sm">
              <span className="flex items-center gap-2">
                <span className="h-2.5 w-2.5 rounded-full bg-success" />
                Indexados
              </span>
              <span className="font-medium text-ink-primary">{status.indexed_documents.toLocaleString('pt-BR')}</span>
            </div>
            <div className="flex items-center justify-between text-sm">
              <span className="flex items-center gap-2">
                <span className="h-2.5 w-2.5 rounded-full bg-warning" />
                Pendentes
              </span>
              <span className="font-medium text-ink-primary">{status.pending_documents.toLocaleString('pt-BR')}</span>
            </div>
            {errorDocs > 0 && (
              <div className="flex items-center justify-between text-sm">
                <span className="flex items-center gap-2">
                  <span className="h-2.5 w-2.5 rounded-full bg-error" />
                  Com erro
                </span>
                <span className="font-medium text-ink-primary">{errorDocs.toLocaleString('pt-BR')}</span>
              </div>
            )}
          </div>

          {/* Progress bar */}
          <div>
            <div className="mb-2 h-3 w-full overflow-hidden rounded-full bg-parchment-muted">
              <div className="flex h-full">
                <div className="bg-success transition-all" style={{ width: `${indexedPct}%` }} />
                <div className="bg-warning transition-all" style={{ width: `${pendingPct}%` }} />
                {errorDocs > 0 && (
                  <div className="bg-error transition-all" style={{ width: `${100 - indexedPct - pendingPct}%` }} />
                )}
              </div>
            </div>
            <p className="text-xs text-ink-tertiary">
              {indexedPct}% indexados
            </p>
          </div>
        </div>

        {/* Last indexing */}
        <div className="mt-4 border-t border-border pt-4">
          <p className="text-sm text-ink-tertiary">
            Última indexação: <span className="font-medium text-ink-secondary">{formatDate(status.last_indexing_at)}</span>
          </p>
        </div>
      </div>

      {/* System info */}
      {health && (
        <div className="rounded-lg border border-border bg-white p-6">
          <h3 className="mb-4 text-sm font-semibold uppercase tracking-wider text-ink-tertiary">Informações do sistema</h3>
          <div className="grid gap-4 sm:grid-cols-3">
            <div>
              <p className="text-xs text-ink-tertiary">Serviço</p>
              <p className="mt-0.5 text-sm font-medium text-ink-primary">{health.service}</p>
            </div>
            <div>
              <p className="text-xs text-ink-tertiary">Versão</p>
              <p className="mt-0.5 text-sm font-medium text-ink-primary">{health.version}</p>
            </div>
            <div>
              <p className="text-xs text-ink-tertiary">Status da API</p>
              <StatusDot color={health.status === 'ok' ? 'green' : 'red'} label={health.status === 'ok' ? 'Online' : health.status} size="sm" />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
