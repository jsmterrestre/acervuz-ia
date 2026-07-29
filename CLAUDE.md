# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview
acervuz.ia (formerly Acervus.ai — infra/container names still use `acervus`) is an on-premise RAG system for law firms. Lawyers search their document collection via chat with citation-backed answers.

## Common Commands

### Local dev (recommended)
```bash
./start-dev.sh    # OpenSearch (docker) + FastAPI :8000 (--reload) + Next.js :3000
./stop-dev.sh
```
Login dev: `admin@acervus.local` / `change-me`. Swagger: http://localhost:8000/docs

### Backend (from `src/backend/`, venv at repo root `.venv/`)
```bash
source ../../.venv/bin/activate
uvicorn app.main:app --port 8000 --reload

# Tests
pytest app/services/execucao_penal/tests/
pytest app/services/execucao_penal/tests/test_calculator.py::test_name   # single test
```

### Frontend (from `src/frontend/`)
```bash
npm run dev
npm run build
npm run lint
npm run type-check    # tsc --noEmit — run after any TS change, zero errors required
```

### Docker Compose (full stack)
```bash
docker-compose up -d                     # api + web + opensearch
docker-compose --profile local-llm up -d # + ollama
docker-compose --profile bot up -d       # + telegram bot
docker-compose --profile monitoring up -d # + opensearch-dashboards :5601
```
Second client instance on the same host (shares OpenSearch, isolated by index prefix): `docker-compose.client.yml` + `.env.client` — see `infrastructure/README.md`.

### Demo seed (`scripts/demo_seed/`)
Fictional acervo (52 PDFs + STJ/TRT ementas) for pilots. Requires backend running:
```bash
python generate_docs.py               # generate PDFs into data/demo/pdfs/
python seed_demo.py [--reset|--dry-run]
python seed_jurisprudencia.py
```

### Deploy
`infrastructure/` has Terraform (EC2 sa-east-1, AWS account 982534364015), Caddyfile, and `deploy.sh` (rsync + compose up). See `infrastructure/README.md`.

## Architecture

### Backend (`src/backend/app/`)
Layered: `routes/` (FastAPI routers, one per domain: auth, chat, documents, search, admin, health) → `services/` (all logic) → `models/database.py` (SQLAlchemy async) + `schemas/` (pydantic). Config is env-driven via pydantic-settings in `app/config.py` (`settings` singleton) — key switches: `llm_mode` (local Ollama / cloud OpenAI), `embedding_mode`, `app_env`, `domain_profile` (`juridico` = legal system prompt + penal-execution tools; `generico` = pure RAG for non-legal clients, e.g. HR). On startup `main.py` refuses to boot outside development if `JWT_SECRET`/`APP_SECRET_KEY` are still `change-me`.

### RAG query flow (`services/rag.py`)
`process_query` / `process_query_stream`: embed query (`embeddings.py`) → `opensearch.hybrid_search` (BM25 + kNN over chunk index) → format context with per-chunk citation metadata → LLM (`llm.py` abstracts Ollama vs OpenAI, streaming and non-streaming). Anti-hallucination policy lives in the system prompt in `rag.py` plus a fallback response when context is insufficient — answers must cite `[Fonte: doc, p. X]` or refuse.

### LLM tool calling (`services/tools.py`)
`calcular_progressao_pena` is a deterministic penal-execution calculator (`services/execucao_penal/` — Lei 13.964/19; the only unit-tested module). `rag.py` detects calc intent (`_detect_calc_intent`) and routes through `generate_response_with_tools*`; the LLM must call the tool, never compute penal dates itself. New tools register in `TOOL_DEFINITIONS` + `execute_tool` (OpenAI function-calling schema).

### Ingestion pipeline (`services/ingestion.py`)
Upload route → `queue_document_processing` (in-process async task, no external queue in MVP) → text extraction (unstructured/python-docx/pypdf, OCR fallback via pytesseract) → chunking (512 tokens, page-number tracking for citations) → embedding → `opensearch.index_chunk`. Document status is tracked in SQLite.

### Frontend (`src/frontend/src/`)
Next.js 14 App Router. `(app)/` route group (chat, documents, admin) is auth-gated via `middleware.ts` + `lib/auth.tsx` (JWT in Authorization header, not cookies). All API calls go through `lib/api.ts`; chat streaming uses SSE via `hooks/use-event-source.ts`.

### Bot (`src/bot/`)
Standalone python-telegram-bot process; talks to the backend over HTTP (`APP_URL`), no direct DB/OpenSearch access.

### Tests
- Real unit tests exist only for `execucao_penal` (pytest).
- `tests/features/*.feature` are Gherkin specs (documentation of expected behavior — no step definitions/automation).

## Conventions
- Backend: Python type hints, async/await, pydantic models
- Frontend: TypeScript, functional components, Tailwind CSS
- API: RESTful JSON, SSE for streaming
- Commits: conventional commits in English
- Conversation: Portuguese (BR); code/technical docs in English, business docs in Portuguese

## Key Principles
1. **Never hallucinate**: Always cite sources, refuse if no evidence
2. **Data stays local**: On-premise first, cloud optional
3. **Simple UX**: If a 55yo lawyer can't use it, it's too complex
4. **Evidence-based**: Every answer shows its sources
