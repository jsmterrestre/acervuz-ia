# MCP de Jurisprudência — Plano de Integração

Documento de pesquisa e plano arquitetural para adicionar consulta a
jurisprudência pública brasileira (STF, STJ, TST e, futuramente, TJs) ao
fluxo de chat da **acervuz.ia**, via Model Context Protocol (MCP).

**Status**: pesquisa concluída, aguardando aprovação antes de implementar.
**Última atualização**: 2026-04-20.

---

## 1. Resumo Executivo

- **Fase 1 (recomendada)**: integrar o MCP server aberto
  [`pdmtt/brlaw_mcp_server`](https://github.com/pdmtt/brlaw_mcp_server) —
  cobre STF, STJ e TST, licença MIT, Python 3.11+, transport stdio,
  prompts em PT-BR pensados para advogado (não para desenvolvedor).
- **Fase 2**: endurecer contrato de API e UX (toggle, badges, opt-in).
- **Fase 3 (médio prazo)**: construir wrapper próprio consumindo
  [DataJud / CNJ](https://datajud-wiki.cnj.jus.br/api-publica/) para
  cobrir TJs estaduais e removing o risco de scraping.
- **APIs comerciais** (Escavador, JusBrasil) descartadas por custo e
  lock-in de vendor.

---

## 2. Candidatos Avaliados

| Candidato | Escopo | Licença | Transport | Status | Veredito |
|---|---|---|---|---|---|
| `pdmtt/brlaw_mcp_server` | STF, STJ, TST | MIT | stdio | Ativo | **Escolhido (F1)** |
| `jxnxts/mcp-brasil` | 200+ tools (governo BR) | MIT | stdio | Ativo | Rejeitado — infla prompt; jurisprudência é subset |
| `cristianoaredes/mcp-dadosbr` | CNPJ/CEP + jurisprudência | MIT | stdio | Ativo | Rejeitado — jurisprudência superficial |
| DataJud / CNJ (API direta) | Todos os tribunais | Pública | HTTPS | Oficial | **Fase 3** — wrapper interno |
| Escavador / JusBrasil | Completo | Comercial | HTTPS | Pago | Rejeitado — custo + lock-in |

---

## 3. Arquitetura Proposta

```
                          ┌──────────────────────┐
                          │  Frontend Next.js    │
                          │  (chat + toggle)     │
                          └──────────┬───────────┘
                                     │  POST /chat  { include_external }
                                     ▼
                          ┌──────────────────────┐
                          │  FastAPI  /chat      │
                          │  rag.process_query   │
                          └──────────┬───────────┘
                                     │
                             ┌───────┴────────┐
                             │ SourceRouter   │  (novo)
                             │  asyncio.gather│
                             └───┬────────┬───┘
                                 │        │
                 ┌───────────────┘        └───────────────┐
                 ▼                                        ▼
       ┌──────────────────┐                    ┌────────────────────┐
       │ hybrid_search    │                    │ MCP brlaw client   │
       │ (OpenSearch)     │                    │ (stdio subprocess) │
       │ = ACERVO         │                    │ = JURISPRUDÊNCIA   │
       └──────────────────┘                    └────────────────────┘
                 │                                        │
                 └──────────────┬─────────────────────────┘
                                ▼
                    ┌─────────────────────────┐
                    │ Prompt com blocos       │
                    │ === ACERVO ===          │
                    │ === JURISPRUDÊNCIA ===  │
                    └─────────────────────────┘
                                │
                                ▼
                          LLM (Ollama/OpenAI)
```

**Princípio-chave**: as duas fontes são roteadas **em paralelo**
(`asyncio.gather`) e o contexto é montado com blocos **rotulados**, para
o LLM nunca confundir "documento do escritório" com "acórdão público".

---

## 4. Pontos de Alteração no Código

### 4.1 Retriever — `src/backend/app/services/rag.py:87-106`

Hoje `process_query` chama `hybrid_search` diretamente. Precisa virar um
`SourceRouter`:

```python
# novo módulo: src/backend/app/services/source_router.py
async def route(query, user_id, filters, include_external: bool):
    tasks = [hybrid_search(...)]
    if include_external and tenant_allows_external(user_id):
        tasks.append(jurisprudence_search(query))
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return merge_labeled(results)  # blocos === ACERVO === / === JURISPRUDÊNCIA ===
```

`process_query` e `process_query_stream` passam a chamar `route` em vez
de `hybrid_search`. `_format_context` precisa preservar os rótulos ao
montar o prompt.

### 4.2 Schema de API — `src/backend/app/schemas/chat.py:17, 24-29`

```python
class ChatMessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)
    conversation_id: int | None = None
    mode: str = "qa"
    filters: SearchFilters | None = None
    include_external: bool = False          # novo

class SourceCitation(BaseModel):
    document_id: int | None = None          # nullable p/ fonte externa
    document_name: str
    page_number: int | None = None
    snippet: str
    relevance_score: float
    source_type: Literal["firm_archive", "external_jurisprudence"] = "firm_archive"
    court: str | None = None                # STF, STJ, TST...
    process_number: str | None = None
    external_url: str | None = None
    decision_date: str | None = None
```

Contrato muda em cascata até `MessageResponse` (linha 55) e frontend.

### 4.3 UI de fontes — `src/frontend/src/components/chat/sources-panel.tsx:29-106`

`SourceCard` precisa de variant visual distinta por `source_type`:

- `firm_archive` → acento dourado + ícone `FileText` + badge "ACERVO".
- `external_jurisprudence` → acento navy + ícone `Scale` + badge
  "JURISPRUDÊNCIA PÚBLICA" + link externo clicável + tribunal/nº processo.

É aqui que a confiança do advogado na ferramenta se ganha ou se perde —
ele precisa distinguir **num relance** o que é documento do escritório do
que é decisão pública.

### 4.4 Novos arquivos

- `src/backend/app/services/source_router.py` — orquestrador.
- `src/backend/app/services/jurisprudence_mcp.py` — cliente do MCP
  brlaw via stdio (subprocess gerenciado + timeout de 30s + circuit breaker).
- `src/backend/app/services/pii_redactor.py` — remove CPF, OAB, nomes de
  parte antes de enviar query para MCP externo (LGPD).
- `src/backend/app/models/tenant_config.py` — adicionar
  `external_jurisprudence_enabled: bool = False`.

---

## 5. UX

- **Toggle** no composer do chat: "Incluir jurisprudência pública"
  (default OFF, persistido por usuário via localStorage + preferência no
  backend).
- **Comando** `/jurisprudencia <tema>` como atalho para consulta focada
  só em fontes externas.
- **Disclaimer** no painel de fontes quando houver citação externa:
  *"Jurisprudência pública obtida de portais oficiais. Verifique sempre
  a vigência e o inteiro teor antes de citar em peça."*
- **Opt-in por tenant** em `TenantConfig` — nenhum tenant tem a função
  ligada até que o admin do escritório autorize explicitamente.

---

## 6. Princípio "dados locais" — análise do trade-off

O CLAUDE.md estabelece "dados ficam locais" como princípio, com "cloud
optional". Jurisprudência é pública por força da
Lei 12.527/2011 (Lei de Acesso à Informação), então o risco não é
exposição de dado público — é a **query do advogado** sair do perímetro,
pois pode conter nomes de partes, nº de processo interno, etc.

**Aceitável se** tivermos simultaneamente:

1. **Opt-in por tenant** (default OFF).
2. **Redação de PII** na query antes de sair (CPF, OAB, nomes).
3. **Audit log** de toda chamada externa (query redigida + timestamp +
   usuário + tribunal consultado).
4. **Indicação visual clara** no chat: ícone discreto "🌐 externo" ao
   lado do toggle quando ativo.

---

## 7. Riscos

| Risco | Severidade | Mitigação |
|---|---|---|
| LLM confunde fontes (cita acervo como se fosse jurisprudência ou vice-versa) | **Crítica** | Prompt com blocos rotulados; testes adversariais de regressão; `source_type` propagado até a UI |
| Portais dos tribunais mudam HTML e quebram scraping do brlaw | Alta | Fase 3 migra para DataJud/APIs oficiais; monitoramento sintético diário; circuit breaker |
| Vazamento de PII na query (LGPD) | Alta | `pii_redactor` obrigatório; opt-in por tenant; audit log |
| Latência do MCP degrada chat | Média | Timeout 30s; retrievers em paralelo; fallback gracioso (só acervo) |
| MCP brlaw é mantido por 1 dev (bus factor) | Média | Fork interno; Fase 3 elimina dependência |

---

## 8. Roadmap em Fases

**Fase 1 — Integração mínima viável** (estimativa: 1 sprint)
- `source_router.py` + `jurisprudence_mcp.py` + `pii_redactor.py`.
- Atualização de `schemas/chat.py` e `SourceCard`.
- Toggle no composer + opt-in por tenant.
- Testes adversariais de confusão de fontes.

**Fase 2 — Endurecimento** (1 sprint)
- Audit log de chamadas externas.
- Circuit breaker e métricas de disponibilidade.
- Comando `/jurisprudencia`.
- Cache curto (Redis) para consultas repetidas.

**Fase 3 — Wrapper próprio DataJud** (2-3 sprints)
- Cliente HTTP direto para API pública do CNJ.
- Cobertura de TJs estaduais (SP prioritário).
- Remoção da dependência do brlaw_mcp_server (ou uso como fallback).

**Fase 4 — Qualificação de decisões** (backlog)
- Detecção de súmulas vinculantes vs. decisões isoladas.
- Filtro por tribunal, órgão julgador, data.
- Ranking por pertinência ao caso do escritório.

---

## 9. Fontes Pesquisadas

- [pdmtt/brlaw_mcp_server](https://github.com/pdmtt/brlaw_mcp_server)
- [jxnxts/mcp-brasil](https://github.com/jxnxts/mcp-brasil)
- [cristianoaredes/mcp-dadosbr](https://github.com/cristianoaredes/mcp-dadosbr)
- [DataJud Wiki CNJ](https://datajud-wiki.cnj.jus.br/api-publica/)
- [LobeHub — Brazilian Law MCP](https://lobehub.com/mcp/pdmtt-brlaw_mcp_server)
