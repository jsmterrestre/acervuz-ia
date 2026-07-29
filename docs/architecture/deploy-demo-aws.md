# Deploy Demo AWS — acervuz.ia

> Plano de deploy do **ambiente de demonstração** pra prospecção de clientes.
> Operacional detalhado vive em [`infrastructure/README.md`](../../infrastructure/README.md).

**Última atualização:** 2026-04-26

## Objetivo

Subir `https://acervuz.ia.br` na AWS São Paulo com o acervo fictício
**Almeida & Prado** (52 peças + 689 ementas) pra reuniões de prospecção com
escritórios de Ribeirão Preto e região.

## Argumentos de venda que esse setup libera

1. *“Roda 100% na AWS São Paulo, dado não sai do Brasil.”*
2. *“Usa Bedrock — mesma infra de IA que bancos brasileiros usam.”*
3. *“Não depende da OpenAI”* (alguns escritórios têm restrição explícita).

## Arquitetura

```
Cliente
   │ HTTPS (Let's Encrypt automático)
   ▼
Caddy (nativo na EC2)
   ├─ basic_auth (demo / <senha>)
   ├─ robots.txt → Disallow: /
   ├─ /api/* → localhost:8000  (FastAPI)
   └─ /*     → localhost:3000  (Next.js)
   │
   ▼
docker compose (em /opt/acervuz/app)
   ├─ api          (FastAPI)        — IAM role → Bedrock
   ├─ web          (Next.js)
   └─ opensearch   (single-node)
```

- **EC2** `t3.large` (2 vCPU / 8 GB) em `sa-east-1`
- **EBS** gp3 50 GB criptografado, `delete_on_termination = false`
- **Elastic IP** fixo
- **IAM role** com `bedrock:InvokeModel` (Anthropic + Titan) e `AmazonSSMManagedInstanceCore`
- **DNS:** registro A manual no Registro.br (`acervuz.ia.br` → EIP)

## Custo estimado

| Item | US$/mês |
|---|---|
| EC2 t3.large | ~70 |
| EBS gp3 50GB | ~5 |
| Bedrock Claude Haiku 3.5 (~100 perguntas/mês) | 1–5 |
| Bedrock Titan Embeddings (ingestão única) | <1 |
| **Total** | **~75–80** |

## Status das fases

### ✅ Fase 1 — Infra (concluída em 2026-04-26)

Entregáveis em `infrastructure/`:
- `terraform/` — EC2 + EIP + SG + IAM (Bedrock + SSM) + user-data
- `Caddyfile` — reverse proxy + HTTPS + basic auth + robots disallow
- `deploy.sh` — rsync + docker compose up
- `README.md` — passo a passo operacional

### ⏳ Fase 2 — Adapter Bedrock no backend (pendente)

Hoje o backend só fala com OpenAI. A IAM role da EC2 já tem permissão pra
Bedrock, falta o código Python que usa boto3.

**Escopo:**
- `src/backend/app/llm/bedrock.py` — cliente LLM (Claude Haiku via
  `bedrock-runtime.converse()`)
- `src/backend/app/embeddings/bedrock.py` — embeddings via Titan v2
- Factory de providers reconhecendo `LLM_PROVIDER=bedrock` e
  `EMBEDDING_PROVIDER=bedrock`
- Autenticação via IAM role (sem `AWS_ACCESS_KEY_ID` no `.env`)

**Modelos alvo:**
- LLM: `anthropic.claude-3-5-haiku-20241022-v1:0` (barato, rápido) — opção de
  upgrade pra Sonnet por config
- Embeddings: `amazon.titan-embed-text-v2:0` (1024 dims)

**Atenção:** primeira chamada Anthropic na conta pode pedir formulário de
"use case" — aprovação imediata.

### ⏳ Fase 3 — Seed do acervo demo Almeida & Prado (pendente)

Script que pega os 52 PDFs + 689 ementas (ver memória
`project_demo_acervo`) e ingere via API de upload do backend, pra demo já
subir com acervo populado.

## Decisões já tomadas

- **DNS via registro A manual no Registro.br** (sem Route 53). Custo
  evitado: US$ 0,50/mês + complexidade de migrar nameservers. Trade-off
  aceito: novos subdomínios futuros vão exigir entrada manual no painel.
- **OpenSearch self-hosted na EC2**, não OpenSearch Service. Razão: piso do
  Service (~US$ 30/mês) não compensa pra demo single-node; Serverless
  inviável (US$ 350/mês de piso).
- **Caddy nativo na EC2**, não em container. Motivo: HTTPS automático sem
  precisar gerenciar volume de certs no compose.
- **`delete_on_termination = false`** — `terraform destroy` preserva o EBS
  (acervo indexado vale ouro pra não reprocessar).

## Próxima sessão — onde retomar

1. Decidir se executa Fase 1 (provisiona AWS) ou pula direto pra Fase 2
   (escreve adapter Bedrock primeiro pra não precisar de OpenAI key).
2. Se for executar Fase 1: usuário precisa ter AWS CLI configurado
   localmente com a conta `982534364015`.
3. Domínio confirmado: **`acervuz.ia.br`** (Registro.br).
