'use client';

import { useState } from 'react';
import { Calculator, ChevronDown, ChevronUp, Copy } from 'lucide-react';

// ── Tipos: refletem o payload de ResultadoExecucao do backend ───────────────

interface EtapaCalculo {
  rotulo: string;
  aplicavel: boolean;
  fracao_aplicada: string | null;
  base_legal: string;
  descricao_regra: string;
  dias_a_cumprir: number | null;
  data_prevista: string | null;
  calculo_texto: string;
  observacoes: string[];
}

export interface ResultadoExecucaoPayload {
  versao_regra: string;
  parametros_recebidos: Record<string, unknown>;
  progressao_fechado_semi: EtapaCalculo;
  progressao_semi_aberto: EtapaCalculo;
  livramento_condicional: EtapaCalculo;
  termino_pena: string;
  detracao_aplicada_dias: number;
  memoria_passo_a_passo: string[];
  disclaimer: string;
  fora_de_escopo: string[];
  avisos: string[];
}

interface CalculoPenaBlockProps {
  payload: ResultadoExecucaoPayload;
}

function formatDate(iso: string | null | undefined): string {
  if (!iso) return '—';
  try {
    const [y, m, d] = iso.split('-');
    return `${d}/${m}/${y}`;
  } catch {
    return iso ?? '—';
  }
}

function buildMarkdown(p: ResultadoExecucaoPayload): string {
  const lines: string[] = [];
  lines.push('## Memória de Cálculo — Execução Penal');
  lines.push('');
  lines.push('**Parâmetros**');
  Object.entries(p.parametros_recebidos).forEach(([k, v]) => {
    lines.push(`- ${k}: ${String(v)}`);
  });
  lines.push('');

  const writeEtapa = (e: EtapaCalculo) => {
    lines.push(`**${e.rotulo}**`);
    if (!e.aplicavel) {
      lines.push(`- ${e.descricao_regra}`);
      lines.push(`- Base legal: ${e.base_legal}`);
      lines.push('');
      return;
    }
    lines.push(`- Fração aplicada: ${e.fracao_aplicada ?? '—'} (${e.base_legal})`);
    lines.push(`- ${e.calculo_texto}`);
    if (e.data_prevista) {
      lines.push(`- **Data prevista: ${formatDate(e.data_prevista)}**`);
    }
    e.observacoes.forEach((o) => lines.push(`- _${o}_`));
    lines.push('');
  };

  writeEtapa(p.progressao_fechado_semi);
  writeEtapa(p.progressao_semi_aberto);
  writeEtapa(p.livramento_condicional);

  lines.push(`**Término da pena**: ${formatDate(p.termino_pena)}`);
  lines.push('');

  if (p.avisos.length > 0) {
    lines.push('**Avisos**');
    p.avisos.forEach((a) => lines.push(`- ⚠️ ${a}`));
    lines.push('');
  }

  lines.push('---');
  lines.push(`⚠️ ${p.disclaimer}`);
  return lines.join('\n');
}

function Etapa({ etapa }: { etapa: EtapaCalculo }) {
  return (
    <div className="border border-border rounded-lg p-3 bg-parchment-soft/50">
      <div className="flex items-start justify-between gap-2 mb-2">
        <div>
          <div className="font-semibold text-sm text-ink-primary">{etapa.rotulo}</div>
          {etapa.aplicavel ? (
            <div className="text-xs text-ink-tertiary mt-0.5">
              {etapa.descricao_regra}
            </div>
          ) : (
            <div className="text-xs text-rose-700 mt-0.5 font-medium">
              {etapa.descricao_regra}
            </div>
          )}
        </div>
        {etapa.aplicavel && etapa.fracao_aplicada && (
          <span
            className="inline-flex items-center gap-1 rounded-full bg-ochre/15 px-2 py-0.5 text-xs font-semibold text-ochre-deep whitespace-nowrap"
            title={etapa.base_legal}
          >
            {etapa.fracao_aplicada}
          </span>
        )}
      </div>

      <div className="text-xs text-ink-secondary mb-1.5">
        <span className="font-medium">Base legal:</span> {etapa.base_legal}
      </div>

      {etapa.aplicavel ? (
        <>
          <div className="text-xs text-ink-secondary leading-relaxed">
            {etapa.calculo_texto}
          </div>
          {etapa.data_prevista && (
            <div className="mt-2 inline-flex items-center gap-2 rounded-md bg-tinta/5 px-2.5 py-1 text-xs font-medium text-ink-primary">
              Data prevista: <strong>{formatDate(etapa.data_prevista)}</strong>
            </div>
          )}
          {etapa.observacoes.length > 0 && (
            <div className="mt-2 text-xs text-ink-tertiary italic">
              {etapa.observacoes.map((o, i) => (
                <div key={i}>↳ {o}</div>
              ))}
            </div>
          )}
        </>
      ) : (
        <div className="text-xs text-rose-700">
          Inaplicável: {etapa.calculo_texto}
        </div>
      )}
    </div>
  );
}

export function CalculoPenaBlock({ payload }: CalculoPenaBlockProps) {
  const [expanded, setExpanded] = useState(true);
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    await navigator.clipboard.writeText(buildMarkdown(payload));
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="my-3 rounded-xl border-2 border-ochre/30 bg-parchment overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between bg-ochre/10 px-4 py-2.5 border-b border-ochre/20">
        <div className="flex items-center gap-2">
          <Calculator size={16} className="text-ochre-deep" />
          <span className="font-semibold text-sm text-ink-primary">
            Memória de Cálculo — Execução Penal
          </span>
        </div>
        <div className="flex items-center gap-1">
          <button
            onClick={handleCopy}
            className="flex items-center gap-1 rounded px-2 py-1 text-xs text-ink-tertiary hover:bg-parchment-muted hover:text-ink-secondary transition-colors"
            title="Copiar memória como markdown"
          >
            <Copy size={12} />
            {copied ? 'Copiado!' : 'Copiar markdown'}
          </button>
          <button
            onClick={() => setExpanded((v) => !v)}
            className="rounded p-1 text-ink-tertiary hover:bg-parchment-muted hover:text-ink-secondary transition-colors"
            aria-label={expanded ? 'Recolher' : 'Expandir'}
          >
            {expanded ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
          </button>
        </div>
      </div>

      {expanded && (
        <div className="p-4 space-y-3">
          {/* Parâmetros */}
          <div className="rounded-lg bg-parchment-soft border border-border p-3">
            <div className="text-xs font-semibold text-ink-secondary mb-1.5">
              Parâmetros considerados
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-3 gap-y-0.5 text-xs text-ink-secondary">
              {Object.entries(payload.parametros_recebidos).map(([k, v]) => (
                <div key={k}>
                  <span className="text-ink-tertiary">{k}:</span>{' '}
                  <span className="font-medium text-ink-primary">{String(v)}</span>
                </div>
              ))}
              <div>
                <span className="text-ink-tertiary">detração aplicada:</span>{' '}
                <span className="font-medium text-ink-primary">
                  {payload.detracao_aplicada_dias} dias
                </span>
              </div>
            </div>
          </div>

          {/* Etapas */}
          <Etapa etapa={payload.progressao_fechado_semi} />
          <Etapa etapa={payload.progressao_semi_aberto} />
          <Etapa etapa={payload.livramento_condicional} />

          {/* Término */}
          <div className="rounded-lg border-2 border-ink-primary/20 bg-tinta/5 p-3">
            <div className="text-xs font-semibold text-ink-secondary mb-1">
              Término da pena
            </div>
            <div className="text-lg font-bold text-ink-primary">
              {formatDate(payload.termino_pena)}
            </div>
          </div>

          {/* Avisos */}
          {payload.avisos.length > 0 && (
            <div className="rounded-lg border border-amber-300 bg-amber-50 p-3">
              <div className="text-xs font-semibold text-amber-900 mb-1">⚠️ Avisos</div>
              <ul className="text-xs text-amber-900 space-y-1">
                {payload.avisos.map((a, i) => (
                  <li key={i}>• {a}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Disclaimer */}
          <div className="rounded-md bg-parchment-muted/60 px-3 py-2 text-[11px] leading-relaxed text-ink-tertiary italic border border-border">
            {payload.disclaimer}
          </div>
        </div>
      )}
    </div>
  );
}
