# Acervus.ai - Technical Architecture (MVP)

> **Acervus.ai** is an on-premise RAG (Retrieval-Augmented Generation) system designed for
> Brazilian law firms. Built on top of OpenRAG concepts (Langflow + OpenSearch), it runs on
> commodity mini-PCs (8-16 GB RAM) via Docker Compose and supports both local LLMs (Ollama)
> and cloud LLMs (OpenAI / Azure OpenAI).

---

## 1. System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                            CLIENT LAYER                                     │
│                                                                             │
│   ┌──────────────────────┐          ┌──────────────────────┐                │
│   │   Web UI (Next.js)   │          │   Telegram Bot        │               │
│   │   :3000              │          │   python-telegram-bot  │              │
│   └──────────┬───────────┘          └──────────┬───────────┘               │
│              │ HTTPS                            │ HTTPS                     │
└──────────────┼──────────────────────────────────┼──────────────────────────┘
               │                                  │
               ▼                                  ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         API GATEWAY / BACKEND                               │
│                                                                             │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │                     FastAPI  (:8000)                                 │   │
│   │                                                                     │   │
│   │  ┌───────────┐  ┌──────────────┐  ┌────────────┐  ┌────────────┐  │   │
│   │  │ Auth/RBAC │  │ Chat Router  │  │ Doc Upload │  │ Search API │  │   │
│   │  │ (JWT)     │  │ (SSE stream) │  │            │  │            │  │   │
│   │  └─────┬─────┘  └──────┬───────┘  └─────┬──────┘  └─────┬──────┘  │   │
│   │        │               │                 │               │         │   │
│   └────────┼───────────────┼─────────────────┼───────────────┼─────────┘   │
│            │               │                 │               │             │
└────────────┼───────────────┼─────────────────┼───────────────┼─────────────┘
             │               │                 │               │
     ┌───────┘       ┌───────┘         ┌───────┘       ┌───────┘
     ▼               ▼                 ▼               ▼
┌─────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐
│ SQLite/ │  │  RAG Engine  │  │  Doc Process │  │  OpenSearch      │
│ Postgres│  │              │  │  Pipeline    │  │  :9200           │
│ :5432   │  │  - Rewriter  │  │              │  │                  │
│         │  │  - Retriever │  │  - Docling/  │  │  - BM25 index    │
│ Users   │  │  - Reranker  │  │    Unstruct. │  │  - kNN index     │
│ Convos  │  │  - Assembler │  │  - Chunker   │  │  - Hybrid search │
│ Audit   │  │  - Generator │  │  - Embedder  │  │                  │
│ Perms   │  │              │  │              │  │                  │
└─────────┘  └──────┬───────┘  └──────┬───────┘  └──────────────────┘
                    │                 │
                    ▼                 ▼
          ┌──────────────────────────────────┐
          │         LLM LAYER                │
          │                                  │
          │  ┌────────────┐ ┌─────────────┐  │
          │  │  Ollama    │ │ Cloud API   │  │
          │  │  :11434    │ │             │  │
          │  │            │ │ - OpenAI    │  │
          │  │ - llama3   │ │ - Azure     │  │
          │  │ - mistral  │ │   OpenAI    │  │
          │  │ - nomic-   │ │             │  │
          │  │   embed    │ │             │  │
          │  └────────────┘ └─────────────┘  │
          └──────────────────────────────────┘

          ┌──────────────────────────────────┐
          │         STORAGE LAYER            │
          │                                  │
          │  ┌────────────┐ ┌─────────────┐  │
          │  │ Local FS   │ │ Redis       │  │
          │  │            │ │ :6379       │  │
          │  │ /data/     │ │             │  │
          │  │  docs/     │ │ - Job queue │  │
          │  │  uploads/  │ │ - Cache     │  │
          │  │  backups/  │ │ - Sessions  │  │
          │  └────────────┘ └─────────────┘  │
          └──────────────────────────────────┘
```

### Request Flow (Chat)

```
User ──► Web UI ──► POST /api/chat/message ──► FastAPI
                                                  │
                                    ┌─────────────┘
                                    ▼
                             Query Rewriter (LLM)
                                    │
                                    ▼
                          ┌─────────────────┐
                          │  Hybrid Search   │
                          │  BM25 + kNN      │
                          │  (OpenSearch)    │
                          └────────┬────────┘
                                   │
                                   ▼
                              Reranker
                                   │
                                   ▼
                          Context Assembly
                          (top-k chunks + citations)
                                   │
                                   ▼
                          LLM Generation
                          (Ollama or Cloud)
                                   │
                                   ▼
                          Post-processing
                          (citation formatting)
                                   │
                                   ▼
                    SSE stream ◄───┘
                       │
                       ▼
                    Web UI (renders incrementally)
```

---

## 2. Component Details

### 2.1 API Backend - FastAPI (Python)

| Aspect | Detail |
|---|---|
| **Technology** | FastAPI 0.110+ / Python 3.11 |
| **Why** | Async-native, SSE support, auto-generated OpenAPI docs, mature ecosystem for ML/NLP |
| **RAM** | ~200-400 MB |
| **CPU** | 1 core minimum, 2 recommended |
| **Configuration** | `.env` file + Pydantic Settings |

**Pros:** Native async, great for streaming responses, huge Python ML ecosystem, fast development.
**Cons:** GIL limits true parallelism (mitigated by async I/O), slightly higher memory than Go/Rust.

**Key responsibilities:**
- REST API endpoints (auth, chat, documents, search, admin)
- SSE streaming for chat responses
- JWT authentication middleware
- RBAC enforcement
- Request validation and rate limiting

### 2.2 Document Processing Pipeline

| Aspect | Detail |
|---|---|
| **Technology** | Docling (IBM) primary, Unstructured.io fallback |
| **Why** | Docling excels at PDF/DOCX with tables and layout; open-source, local |
| **RAM** | 500 MB - 2 GB (depends on document complexity) |
| **CPU** | 2+ cores recommended (extraction is CPU-intensive) |
| **Configuration** | Pipeline config YAML + env vars |

**Pipeline stages:**
```
Upload ──► Validate ──► Extract Text ──► Clean/Normalize ──► Chunk ──► Embed ──► Index
  │                        │                                    │         │         │
  ▼                        ▼                                    ▼         ▼         ▼
Store raw file       Docling/Unstruct.                   Recursive    Model     OpenSearch
to filesystem        OCR if needed                       splitter     embed     bulk index
                                                         (512 tok,
                                                          50 overlap)
```

**Supported formats (MVP):** PDF, DOCX, DOC, TXT, RTF, ODT
**Chunking strategy:** Recursive character splitter, 512 tokens, 50-token overlap, metadata-aware (preserves page numbers, headers).

**Pros (Docling):** Excellent table extraction, layout-aware, open-source.
**Cons (Docling):** Newer project, smaller community than Unstructured.

### 2.3 Embedding Service

| Aspect | Detail |
|---|---|
| **Local model** | `intfloat/multilingual-e5-large` (560M params, 1024-dim) |
| **Cloud model** | OpenAI `text-embedding-3-small` (1536-dim) |
| **RAM (local)** | ~2 GB for model + inference |
| **CPU** | 2+ cores; benefits greatly from GPU |
| **Configuration** | `EMBEDDING_PROVIDER=local|openai` in `.env` |

**Why multilingual-e5-large:** Best open-source multilingual embedding model; critical for Portuguese legal text. Outperforms alternatives on non-English retrieval benchmarks.

**Fallback for low-RAM:** `intfloat/multilingual-e5-base` (278M params, 768-dim, ~1 GB RAM).

**Pros (local):** No data leaves premises, no API costs, predictable latency.
**Cons (local):** Uses significant RAM, slower than cloud on large batches.

### 2.4 Vector Store - OpenSearch

| Aspect | Detail |
|---|---|
| **Technology** | OpenSearch 2.12+ |
| **Why** | Hybrid search (BM25 + kNN) in single engine, open-source, mature |
| **RAM** | 1-4 GB (configurable heap) |
| **CPU** | 2 cores minimum |
| **Configuration** | `opensearch.yml` + index templates |

**Index design:**
```
acervus-chunks (primary index)
├── text: keyword + text (BM25)
├── embedding: knn_vector (HNSW, dim=1024 or 1536)
├── document_id: keyword
├── page_number: integer
├── position: integer
├── metadata: object (client, case, type, tags)
└── created_at: date
```

**Hybrid search strategy:** Reciprocal Rank Fusion (RRF) combining BM25 lexical scores with kNN cosine similarity scores.

**Pros:** Single engine for both lexical and semantic search, proven at scale, great for Portuguese with custom analyzers.
**Cons:** Higher RAM than purpose-built vector DBs (Chroma, Qdrant), more complex configuration.

### 2.5 LLM Router

| Aspect | Detail |
|---|---|
| **Local** | Ollama with `llama3:8b-instruct` or `mistral:7b-instruct` |
| **Cloud** | OpenAI `gpt-4o-mini` / Azure OpenAI equivalent |
| **RAM (Ollama)** | 4-8 GB for 7B-8B model (quantized Q4) |
| **CPU** | 4+ cores recommended; GPU dramatically improves speed |
| **Configuration** | `LLM_PROVIDER=ollama|openai|azure` in `.env` |

**Router logic:**
```python
# Simplified LLM Router
if config.LLM_PROVIDER == "ollama":
    return OllamaClient(model=config.OLLAMA_MODEL, base_url=config.OLLAMA_URL)
elif config.LLM_PROVIDER == "openai":
    return OpenAIClient(model=config.OPENAI_MODEL, api_key=config.OPENAI_API_KEY)
elif config.LLM_PROVIDER == "azure":
    return AzureOpenAIClient(...)
```

**Pros (Ollama):** Full data sovereignty, no per-token cost, works offline.
**Cons (Ollama):** Slower generation (especially without GPU), limited context window on small models, lower quality than GPT-4o.

### 2.6 Web UI

| Aspect | Detail |
|---|---|
| **Technology** | Next.js 14 (App Router) + Tailwind CSS + shadcn/ui |
| **Why** | SSR for fast initial load, great DX, component library |
| **RAM** | ~150-300 MB (Node process) |
| **Configuration** | `NEXT_PUBLIC_API_URL` env var |

**Key pages:**
- `/login` - Authentication
- `/chat` - Main chat interface with conversation history
- `/documents` - Document management (upload, list, search)
- `/admin` - User management, audit logs, system settings

**Pros:** Excellent TypeScript support, SSR, huge ecosystem, shadcn/ui components.
**Cons:** Node.js dependency adds to stack, heavier than pure SPA for this use case.

**Alternative (low-resource):** React SPA with Vite (no SSR server needed, serves as static files from FastAPI).

### 2.7 Telegram Bot

| Aspect | Detail |
|---|---|
| **Technology** | `python-telegram-bot` 21+ |
| **RAM** | ~50-100 MB |
| **Configuration** | `TELEGRAM_BOT_TOKEN` in `.env` |

**Capabilities (MVP):** Text Q&A only (no document upload via Telegram). Uses same RAG pipeline as Web UI.

### 2.8 Auth & RBAC

| Aspect | Detail |
|---|---|
| **Technology** | JWT (PyJWT) + bcrypt + SQLite/PostgreSQL |
| **Token lifetime** | Access: 30 min, Refresh: 7 days |
| **Roles** | `admin`, `lawyer`, `assistant`, `viewer` |

**Permission model:**
```
admin     → full access (user management, audit, all documents)
lawyer    → CRUD own documents, chat, search all permitted docs
assistant → upload documents, chat, search permitted docs
viewer    → read-only: chat and search only
```

**Scope-based access:** Permissions can be scoped by `client_name` or `case_number`, allowing lawyers to restrict access to specific client matters.

### 2.9 File Storage

```
/data/
├── documents/
│   ├── raw/              # Original uploaded files
│   │   └── {doc_id}/
│   │       └── {filename}
│   ├── processed/        # Extracted text, cleaned
│   │   └── {doc_id}/
│   │       ├── text.txt
│   │       ├── pages.json
│   │       └── tables.json
│   └── thumbnails/       # PDF page thumbnails (optional)
├── models/               # Local embedding models cache
├── backups/              # SQLite/PostgreSQL backups
└── logs/                 # Application logs
```

### 2.10 Queue - Redis

| Aspect | Detail |
|---|---|
| **Technology** | Redis 7 + `rq` (Redis Queue) or `arq` |
| **RAM** | 50-100 MB |
| **Fallback** | In-process `asyncio.Queue` for single-worker deploys |

**Queue jobs:** Document processing (extract, chunk, embed, index), bulk re-indexing, scheduled backups.

---

## 3. Data Model

### Entity-Relationship Diagram

```
┌──────────────┐       ┌────────────────────┐       ┌──────────────────┐
│    User      │       │    Permission      │       │   AuditLog       │
├──────────────┤       ├────────────────────┤       ├──────────────────┤
│ PK id        │──┐    │ PK id             │       │ PK id            │
│ name         │  ├───▶│ FK user_id        │       │ FK user_id       │◄──┐
│ email (UQ)   │  │    │ scope_type        │       │ action           │   │
│ password_hash│  │    │ scope_value       │       │ details (JSON)   │   │
│ role (enum)  │  │    │ access_level      │       │ ip_address       │   │
│ is_active    │  │    │ created_at        │       │ created_at       │   │
│ created_at   │  │    └────────────────────┘       └──────────────────┘   │
│ updated_at   │  │                                                        │
└──────┬───────┘  │                                                        │
       │          │    ┌────────────────────┐                              │
       │          │    │   Conversation     │                              │
       │          │    ├────────────────────┤                              │
       │          ├───▶│ PK id             │                              │
       │          │    │ FK user_id        │                              │
       │          │    │ title             │                              │
       │          │    │ created_at        │       ┌──────────────────┐   │
       │          │    │ updated_at        │       │    Message       │   │
       │          │    └────────┬───────────┘       ├──────────────────┤   │
       │          │             │                   │ PK id            │   │
       │          │             └──────────────────▶│ FK conversation_id│  │
       │          │                                 │ role (enum)      │   │
       │          │                                 │ content (text)   │   │
       │          │                                 │ sources (JSON[]) │   │
       │          │                                 │ token_count      │   │
       │          │                                 │ latency_ms       │   │
       │          │                                 │ created_at       │   │
       │          │                                 └──────────────────┘   │
       │          │                                                        │
       │          │    ┌────────────────────┐       ┌──────────────────┐   │
       │          │    │    Document        │       │ DocumentVersion  │   │
       │          │    ├────────────────────┤       ├──────────────────┤   │
       │          └───▶│ PK id             │──────▶│ PK id            │   │
       │               │ filename          │       │ FK document_id   │   │
       │               │ file_path         │       │ version (int)    │   │
       │               │ file_hash (SHA256)│       │ file_hash        │   │
       │               │ size_bytes        │       │ file_path        │   │
       │               │ mime_type         │       │ created_at       │   │
       │               │ status (enum)     │       └──────────────────┘   │
       │               │ chunk_count       │                              │
       │               │ FK uploaded_by    │       ┌──────────────────┐   │
       │               │ created_at        │       │ DocumentMetadata │   │
       │               │ updated_at        │       ├──────────────────┤   │
       │               └────────┬──────────┘──────▶│ FK document_id PK│  │
       │                        │                   │ client_name      │   │
       │                        │                   │ case_number      │   │
       │                        │                   │ doc_type (enum)  │   │
       │                        │                   │ author           │   │
       │                        │                   │ tags (JSON[])    │   │
       │                        │                   │ document_date    │   │
       │                        │                   │ jurisdiction     │   │
       │                        │                   │ court            │   │
       │                        │                   └──────────────────┘   │
       │                        │                                          │
       │                        │              ┌──────────────────────┐    │
       │                        └─────────────▶│       Chunk          │    │
       │                                       ├──────────────────────┤    │
       └───────────────────────────────────────│ PK id                │───┘
                                               │ FK document_id       │
                                               │ content (text)       │
                                               │ content_hash         │
                                               │ page_number          │
                                               │ position (int)       │
                                               │ token_count          │
                                               │ opensearch_id        │
                                               │ created_at           │
                                               └──────────────────────┘
                                               (embedding stored in
                                                OpenSearch, not in DB)
```

### Detailed Schema (SQL)

```sql
-- ============================================================
-- Users & Auth
-- ============================================================

CREATE TABLE users (
    id              TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    name            TEXT NOT NULL,
    email           TEXT NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    role            TEXT NOT NULL CHECK (role IN ('admin', 'lawyer', 'assistant', 'viewer')),
    is_active       BOOLEAN NOT NULL DEFAULT 1,
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE permissions (
    id              TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id         TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    scope_type      TEXT NOT NULL CHECK (scope_type IN ('global', 'client', 'case')),
    scope_value     TEXT,  -- NULL for global, client_name or case_number
    access_level    TEXT NOT NULL CHECK (access_level IN ('read', 'write', 'admin')),
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, scope_type, scope_value)
);

-- ============================================================
-- Documents
-- ============================================================

CREATE TABLE documents (
    id              TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    filename        TEXT NOT NULL,
    file_path       TEXT NOT NULL,
    file_hash       TEXT NOT NULL,  -- SHA-256
    size_bytes      INTEGER NOT NULL,
    mime_type       TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending', 'processing', 'indexed', 'failed', 'archived')),
    chunk_count     INTEGER DEFAULT 0,
    uploaded_by     TEXT NOT NULL REFERENCES users(id),
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_documents_uploaded_by ON documents(uploaded_by);
CREATE INDEX idx_documents_file_hash ON documents(file_hash);

CREATE TABLE document_versions (
    id              TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    document_id     TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    version         INTEGER NOT NULL,
    file_hash       TEXT NOT NULL,
    file_path       TEXT NOT NULL,
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(document_id, version)
);

CREATE TABLE document_metadata (
    document_id     TEXT PRIMARY KEY REFERENCES documents(id) ON DELETE CASCADE,
    client_name     TEXT,
    case_number     TEXT,
    doc_type        TEXT CHECK (doc_type IN (
                        'peticao', 'contrato', 'procuracao', 'sentenca',
                        'acordao', 'parecer', 'notificacao', 'oficio',
                        'certidao', 'declaracao', 'outro'
                    )),
    author          TEXT,
    tags            TEXT DEFAULT '[]',  -- JSON array
    document_date   DATE,
    jurisdiction    TEXT,
    court           TEXT,
    updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_metadata_client ON document_metadata(client_name);
CREATE INDEX idx_metadata_case ON document_metadata(case_number);
CREATE INDEX idx_metadata_type ON document_metadata(doc_type);

-- ============================================================
-- Chunks (metadata only; vectors stored in OpenSearch)
-- ============================================================

CREATE TABLE chunks (
    id              TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    document_id     TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    content         TEXT NOT NULL,
    content_hash    TEXT NOT NULL,
    page_number     INTEGER,
    position        INTEGER NOT NULL,  -- sequential position within document
    token_count     INTEGER NOT NULL,
    opensearch_id   TEXT,  -- reference to OpenSearch document
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_chunks_document ON chunks(document_id);

-- ============================================================
-- Conversations & Messages
-- ============================================================

CREATE TABLE conversations (
    id              TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id         TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title           TEXT,
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_conversations_user ON conversations(user_id);

CREATE TABLE messages (
    id              TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    conversation_id TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role            TEXT NOT NULL CHECK (role IN ('user', 'assistant', 'system')),
    content         TEXT NOT NULL,
    sources         TEXT DEFAULT '[]',  -- JSON array of {chunk_id, document_id, page, score}
    token_count     INTEGER,
    latency_ms      INTEGER,
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_messages_conversation ON messages(conversation_id);

-- ============================================================
-- Audit Log
-- ============================================================

CREATE TABLE audit_logs (
    id              TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    user_id         TEXT REFERENCES users(id) ON DELETE SET NULL,
    action          TEXT NOT NULL,  -- 'login', 'upload', 'search', 'chat', 'delete', 'admin.*'
    details         TEXT,           -- JSON with action-specific data
    ip_address      TEXT,
    created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_user ON audit_logs(user_id);
CREATE INDEX idx_audit_action ON audit_logs(action);
CREATE INDEX idx_audit_created ON audit_logs(created_at);
```

---

## 4. API Design

Base URL: `http://localhost:8000/api`

All responses follow the envelope:
```json
{
  "success": true,
  "data": { ... },
  "error": null
}
```

Error responses:
```json
{
  "success": false,
  "data": null,
  "error": {
    "code": "UNAUTHORIZED",
    "message": "Invalid credentials"
  }
}
```

---

### 4.1 Authentication

#### `POST /api/auth/login`

**Request:**
```json
{
  "email": "maria@escritorio.com.br",
  "password": "senhaSegura123"
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer",
    "expires_in": 1800,
    "user": {
      "id": "a1b2c3d4e5f6",
      "name": "Maria Silva",
      "email": "maria@escritorio.com.br",
      "role": "lawyer"
    }
  }
}
```

#### `POST /api/auth/register`

> Admin-only endpoint. New users are created by admins.

**Request:**
```json
{
  "name": "João Santos",
  "email": "joao@escritorio.com.br",
  "password": "senhaSegura456",
  "role": "assistant"
}
```

**Response (201):**
```json
{
  "success": true,
  "data": {
    "id": "b2c3d4e5f6a7",
    "name": "João Santos",
    "email": "joao@escritorio.com.br",
    "role": "assistant",
    "created_at": "2026-04-12T10:30:00Z"
  }
}
```

#### `POST /api/auth/refresh`

**Request:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "expires_in": 1800
  }
}
```

---

### 4.2 Chat

#### `GET /api/chat/conversations`

**Headers:** `Authorization: Bearer <token>`

**Query params:** `?page=1&limit=20`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "conversations": [
      {
        "id": "conv_001",
        "title": "Prazo recursal caso Silva",
        "message_count": 12,
        "created_at": "2026-04-10T14:22:00Z",
        "updated_at": "2026-04-10T15:01:00Z"
      },
      {
        "id": "conv_002",
        "title": "Cláusulas contrato locação",
        "message_count": 5,
        "created_at": "2026-04-09T09:15:00Z",
        "updated_at": "2026-04-09T09:45:00Z"
      }
    ],
    "total": 24,
    "page": 1,
    "limit": 20
  }
}
```

#### `POST /api/chat/message`

**Headers:** `Authorization: Bearer <token>`, `Accept: text/event-stream`

**Request:**
```json
{
  "conversation_id": "conv_001",
  "content": "Qual o prazo para interpor recurso de apelação no caso Silva vs. Banco XYZ?",
  "filters": {
    "client_name": "Silva",
    "doc_types": ["sentenca", "acordao"]
  }
}
```

**Response (200, SSE stream):**
```
event: start
data: {"message_id": "msg_042", "conversation_id": "conv_001"}

event: chunk
data: {"text": "Com base nos documentos do caso "}

event: chunk
data: {"text": "Silva vs. Banco XYZ, o prazo para "}

event: chunk
data: {"text": "interpor recurso de apelação é de **15 dias úteis**, "}

event: chunk
data: {"text": "conforme art. 1.003, §5º do CPC."}

event: sources
data: {"sources": [
  {
    "document_id": "doc_123",
    "filename": "sentenca_silva_xyz.pdf",
    "page": 12,
    "chunk_id": "chk_456",
    "relevance_score": 0.92,
    "snippet": "...fica estipulado o prazo recursal de 15 dias úteis..."
  },
  {
    "document_id": "doc_124",
    "filename": "cpc_art_1003.pdf",
    "page": 3,
    "chunk_id": "chk_789",
    "relevance_score": 0.87,
    "snippet": "Art. 1.003. O prazo para interposição de recurso..."
  }
]}

event: done
data: {"token_count": 156, "latency_ms": 2340}
```

#### `POST /api/chat/message` (new conversation)

**Request:**
```json
{
  "conversation_id": null,
  "content": "Resuma o contrato de prestação de serviços do cliente Oliveira"
}
```

**Response:** Same SSE format. `conversation_id` in `start` event will be the newly created ID.

---

### 4.3 Documents

#### `POST /api/documents/upload`

**Headers:** `Authorization: Bearer <token>`, `Content-Type: multipart/form-data`

**Request (multipart):**
```
file: <binary PDF/DOCX>
client_name: "Silva"
case_number: "0001234-56.2026.8.19.0001"
doc_type: "peticao"
tags: ["recurso", "apelação"]
```

**Response (202 Accepted):**
```json
{
  "success": true,
  "data": {
    "id": "doc_200",
    "filename": "peticao_apelacao_silva.pdf",
    "size_bytes": 524288,
    "mime_type": "application/pdf",
    "status": "pending",
    "message": "Document queued for processing"
  }
}
```

#### `GET /api/documents`

**Query params:** `?page=1&limit=20&status=indexed&client_name=Silva&doc_type=peticao`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "documents": [
      {
        "id": "doc_123",
        "filename": "sentenca_silva_xyz.pdf",
        "size_bytes": 1048576,
        "mime_type": "application/pdf",
        "status": "indexed",
        "chunk_count": 45,
        "metadata": {
          "client_name": "Silva",
          "case_number": "0001234-56.2026.8.19.0001",
          "doc_type": "sentenca",
          "tags": ["sentença", "banco"]
        },
        "uploaded_by": {
          "id": "a1b2c3d4e5f6",
          "name": "Maria Silva"
        },
        "created_at": "2026-04-08T11:00:00Z"
      }
    ],
    "total": 156,
    "page": 1,
    "limit": 20
  }
}
```

#### `GET /api/documents/:id`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "id": "doc_123",
    "filename": "sentenca_silva_xyz.pdf",
    "file_path": "/data/documents/raw/doc_123/sentenca_silva_xyz.pdf",
    "file_hash": "sha256:a1b2c3d4...",
    "size_bytes": 1048576,
    "mime_type": "application/pdf",
    "status": "indexed",
    "chunk_count": 45,
    "metadata": {
      "client_name": "Silva",
      "case_number": "0001234-56.2026.8.19.0001",
      "doc_type": "sentenca",
      "author": "Juiz Dr. Carlos Mendes",
      "tags": ["sentença", "banco", "consumidor"],
      "document_date": "2026-03-15",
      "jurisdiction": "RJ",
      "court": "19ª Vara Cível"
    },
    "versions": [
      {"version": 1, "file_hash": "sha256:a1b2c3d4...", "created_at": "2026-04-08T11:00:00Z"}
    ],
    "uploaded_by": {
      "id": "a1b2c3d4e5f6",
      "name": "Maria Silva"
    },
    "created_at": "2026-04-08T11:00:00Z",
    "updated_at": "2026-04-08T11:05:00Z"
  }
}
```

---

### 4.4 Search

#### `POST /api/search`

**Request:**
```json
{
  "query": "cláusula de rescisão contratual por inadimplemento",
  "filters": {
    "client_name": "Oliveira",
    "doc_types": ["contrato"],
    "date_range": {
      "from": "2025-01-01",
      "to": "2026-12-31"
    }
  },
  "limit": 10,
  "search_type": "hybrid"
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "results": [
      {
        "chunk_id": "chk_301",
        "document_id": "doc_150",
        "filename": "contrato_prestacao_oliveira.pdf",
        "page_number": 8,
        "content": "CLÁUSULA DÉCIMA SEGUNDA - DA RESCISÃO. O presente contrato poderá ser rescindido por qualquer das partes em caso de inadimplemento...",
        "score": 0.94,
        "metadata": {
          "client_name": "Oliveira",
          "doc_type": "contrato",
          "document_date": "2025-06-15"
        }
      }
    ],
    "total": 3,
    "search_type": "hybrid",
    "latency_ms": 120
  }
}
```

---

### 4.5 Admin

#### `GET /api/admin/users`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "users": [
      {
        "id": "a1b2c3d4e5f6",
        "name": "Maria Silva",
        "email": "maria@escritorio.com.br",
        "role": "admin",
        "is_active": true,
        "document_count": 45,
        "last_login": "2026-04-12T08:00:00Z",
        "created_at": "2026-01-15T10:00:00Z"
      }
    ],
    "total": 8
  }
}
```

#### `GET /api/admin/audit`

**Query params:** `?page=1&limit=50&user_id=a1b2c3d4&action=upload&from=2026-04-01`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "logs": [
      {
        "id": "aud_001",
        "user": {"id": "a1b2c3d4e5f6", "name": "Maria Silva"},
        "action": "upload",
        "details": {
          "document_id": "doc_200",
          "filename": "peticao_apelacao_silva.pdf"
        },
        "ip_address": "192.168.1.100",
        "created_at": "2026-04-12T10:30:00Z"
      }
    ],
    "total": 1240,
    "page": 1,
    "limit": 50
  }
}
```

---

### 4.6 Health

#### `GET /api/health`

**Response (200):**
```json
{
  "success": true,
  "data": {
    "status": "healthy",
    "version": "0.1.0",
    "uptime_seconds": 86400,
    "services": {
      "database": {"status": "ok", "latency_ms": 2},
      "opensearch": {"status": "ok", "latency_ms": 15, "documents": 12450},
      "ollama": {"status": "ok", "model": "llama3:8b-instruct", "latency_ms": 50},
      "redis": {"status": "ok", "latency_ms": 1},
      "disk": {"status": "ok", "free_gb": 120.5}
    },
    "config": {
      "llm_provider": "ollama",
      "embedding_provider": "local",
      "environment": "production"
    }
  }
}
```

---

## 5. RAG Pipeline Design

### Detailed Flow

```
                         User Query
                             │
                             ▼
                 ┌───────────────────────┐
            ①   │    Query Processing    │
                 │                       │
                 │  - Language detection  │
                 │  - Intent classif.    │
                 │  - Query rewrite      │
                 │    (LLM expands       │
                 │     legal terms)      │
                 └───────────┬───────────┘
                             │
              Original + Rewritten queries
                             │
                             ▼
                 ┌───────────────────────┐
            ②   │    Hybrid Search       │
                 │                       │
                 │  ┌─────────────────┐  │
                 │  │ BM25 (lexical)  │  │  ── exact legal terms,
                 │  │ top-50          │  │     case numbers, names
                 │  └────────┬────────┘  │
                 │           │           │
                 │  ┌────────┴────────┐  │
                 │  │ kNN (semantic)  │  │  ── conceptual similarity,
                 │  │ top-50          │  │     paraphrases
                 │  └────────┬────────┘  │
                 │           │           │
                 │  ┌────────┴────────┐  │
                 │  │ RRF Fusion      │  │  ── Reciprocal Rank Fusion
                 │  │ merged top-20   │  │     score = Σ 1/(k + rank_i)
                 │  └─────────────────┘  │
                 └───────────┬───────────┘
                             │
                     20 candidate chunks
                             │
                             ▼
                 ┌───────────────────────┐
            ③   │    Reranking           │
                 │                       │
                 │  Cross-encoder model  │
                 │  (ms-marco-MiniLM     │
                 │   or Cohere rerank)   │
                 │                       │
                 │  Input: query + each  │
                 │  chunk pair           │
                 │  Output: top-5 with   │
                 │  refined scores       │
                 └───────────┬───────────┘
                             │
                      5 best chunks
                             │
                             ▼
                 ┌───────────────────────┐
            ④   │  Context Assembly      │
                 │                       │
                 │  - Deduplicate chunks  │
                 │  - Order by document  │
                 │    + page number      │
                 │  - Assign citation    │
                 │    labels [1], [2]... │
                 │  - Build context      │
                 │    string with        │
                 │    source markers     │
                 │  - Estimate tokens    │
                 │    (fit within LLM    │
                 │     context window)   │
                 └───────────┬───────────┘
                             │
                    Structured context
                             │
                             ▼
                 ┌───────────────────────┐
            ⑤   │  LLM Generation        │
                 │                       │
                 │  System prompt:       │
                 │  "You are a legal     │
                 │   research assistant  │
                 │   for a Brazilian     │
                 │   law firm. Answer    │
                 │   based ONLY on the   │
                 │   provided context.   │
                 │   Cite sources using  │
                 │   [1], [2] notation.  │
                 │   If unsure, say so." │
                 │                       │
                 │  + assembled context  │
                 │  + conversation hist. │
                 │  + user query         │
                 │                       │
                 │  Stream via SSE       │
                 └───────────┬───────────┘
                             │
                     LLM token stream
                             │
                             ▼
                 ┌───────────────────────┐
            ⑥   │  Post-processing       │
                 │                       │
                 │  - Map [1],[2] to     │
                 │    actual doc/page    │
                 │  - Format citations   │
                 │    with links         │
                 │  - Validate all refs  │
                 │    exist in context   │
                 │  - Remove hallucinated│
                 │    citations          │
                 └───────────┬───────────┘
                             │
                             ▼
                 ┌───────────────────────┐
            ⑦   │  Response + Sources    │
                 │                       │
                 │  {                    │
                 │    "answer": "...",   │
                 │    "sources": [       │
                 │      {doc, page,      │
                 │       snippet, score} │
                 │    ]                  │
                 │  }                    │
                 │                       │
                 │  → Save to messages   │
                 │  → Log to audit       │
                 └───────────────────────┘
```

### System Prompt (Default)

```
Você é um assistente jurídico especializado que auxilia advogados de um escritório brasileiro.

REGRAS:
1. Responda APENAS com base no contexto fornecido abaixo. Não invente informações.
2. Se a resposta não puder ser encontrada no contexto, diga claramente: "Não encontrei essa informação nos documentos disponíveis."
3. Cite suas fontes usando a notação [1], [2], etc.
4. Use linguagem jurídica precisa e formal.
5. Quando mencionar prazos, artigos de lei ou jurisprudência, seja específico.
6. Nunca forneça aconselhamento jurídico — apenas apresente as informações encontradas nos documentos.

CONTEXTO:
{context}

HISTÓRICO DA CONVERSA:
{history}

PERGUNTA DO USUÁRIO:
{query}
```

### Query Rewriting Prompt

```
Reescreva a consulta do usuário para otimizar a busca em documentos jurídicos brasileiros.
Expanda abreviações legais, adicione sinônimos jurídicos relevantes.

Consulta original: {query}
Retorne APENAS a consulta reescrita, sem explicações.
```

---

## 6. Docker Compose Architecture

```yaml
# docker-compose.yml
# Acervus.ai - On-Premise RAG for Law Firms
# Usage: docker compose up -d
# Profiles:
#   default  → api + web + opensearch (minimum)
#   full     → all services including ollama, redis, telegram
#   dev      → includes opensearch-dashboards

version: "3.8"

x-common: &common
  restart: unless-stopped
  logging:
    driver: json-file
    options:
      max-size: "10m"
      max-file: "3"

services:
  # ================================================================
  # API Backend (FastAPI)
  # ================================================================
  api:
    <<: *common
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: acervus-api
    ports:
      - "${API_PORT:-8000}:8000"
    environment:
      - DATABASE_URL=${DATABASE_URL:-sqlite:///data/db/acervus.db}
      - OPENSEARCH_URL=http://opensearch:9200
      - REDIS_URL=redis://redis:6379/0
      - OLLAMA_URL=http://ollama:11434
      - LLM_PROVIDER=${LLM_PROVIDER:-ollama}
      - EMBEDDING_PROVIDER=${EMBEDDING_PROVIDER:-local}
      - OPENAI_API_KEY=${OPENAI_API_KEY:-}
      - AZURE_OPENAI_ENDPOINT=${AZURE_OPENAI_ENDPOINT:-}
      - AZURE_OPENAI_KEY=${AZURE_OPENAI_KEY:-}
      - JWT_SECRET=${JWT_SECRET}
      - ADMIN_EMAIL=${ADMIN_EMAIL:-admin@acervus.local}
      - ADMIN_PASSWORD=${ADMIN_PASSWORD:-changeme}
      - LOG_LEVEL=${LOG_LEVEL:-info}
      - WORKERS=${API_WORKERS:-2}
    volumes:
      - acervus-data:/data
      - acervus-models:/models
    networks:
      - acervus-net
    depends_on:
      opensearch:
        condition: service_healthy
    deploy:
      resources:
        limits:
          memory: 2G
          cpus: "2.0"
        reservations:
          memory: 512M
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 30s

  # ================================================================
  # Web Frontend (Next.js)
  # ================================================================
  web:
    <<: *common
    build:
      context: ./frontend
      dockerfile: Dockerfile
      args:
        - NEXT_PUBLIC_API_URL=${NEXT_PUBLIC_API_URL:-http://localhost:8000}
    container_name: acervus-web
    ports:
      - "${WEB_PORT:-3000}:3000"
    networks:
      - acervus-net
    depends_on:
      api:
        condition: service_healthy
    deploy:
      resources:
        limits:
          memory: 512M
          cpus: "0.5"
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3000"]
      interval: 30s
      timeout: 5s
      retries: 3

  # ================================================================
  # OpenSearch (Vector + Text Search)
  # ================================================================
  opensearch:
    <<: *common
    image: opensearchproject/opensearch:2.12.0
    container_name: acervus-opensearch
    environment:
      - cluster.name=acervus-cluster
      - node.name=acervus-node-1
      - discovery.type=single-node
      - bootstrap.memory_lock=true
      - "OPENSEARCH_JAVA_OPTS=-Xms${OPENSEARCH_HEAP:-512m} -Xmx${OPENSEARCH_HEAP:-512m}"
      - DISABLE_SECURITY_PLUGIN=true  # Internal network only; TLS at reverse proxy
      - plugins.security.disabled=true
    ulimits:
      memlock:
        soft: -1
        hard: -1
      nofile:
        soft: 65536
        hard: 65536
    volumes:
      - opensearch-data:/usr/share/opensearch/data
    ports:
      - "${OPENSEARCH_PORT:-9200}:9200"
    networks:
      - acervus-net
    deploy:
      resources:
        limits:
          memory: ${OPENSEARCH_MEM_LIMIT:-2G}
          cpus: "2.0"
        reservations:
          memory: 1G
    healthcheck:
      test: ["CMD-SHELL", "curl -f http://localhost:9200/_cluster/health || exit 1"]
      interval: 30s
      timeout: 10s
      retries: 5
      start_period: 60s

  # ================================================================
  # OpenSearch Dashboards (Dev only)
  # ================================================================
  opensearch-dashboards:
    <<: *common
    image: opensearchproject/opensearch-dashboards:2.12.0
    container_name: acervus-dashboards
    profiles: ["dev"]
    ports:
      - "5601:5601"
    environment:
      - OPENSEARCH_HOSTS=["http://opensearch:9200"]
      - DISABLE_SECURITY_DASHBOARDS_PLUGIN=true
    networks:
      - acervus-net
    depends_on:
      opensearch:
        condition: service_healthy

  # ================================================================
  # Ollama (Local LLM)
  # ================================================================
  ollama:
    <<: *common
    image: ollama/ollama:latest
    container_name: acervus-ollama
    profiles: ["full", "ollama"]
    ports:
      - "${OLLAMA_PORT:-11434}:11434"
    volumes:
      - ollama-data:/root/.ollama
    networks:
      - acervus-net
    deploy:
      resources:
        limits:
          memory: ${OLLAMA_MEM_LIMIT:-8G}
          cpus: "4.0"
        # Uncomment for GPU support:
        # reservations:
        #   devices:
        #     - driver: nvidia
        #       count: 1
        #       capabilities: [gpu]
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:11434/api/tags"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 30s

  # ================================================================
  # Redis (Job Queue + Cache)
  # ================================================================
  redis:
    <<: *common
    image: redis:7-alpine
    container_name: acervus-redis
    profiles: ["full", "redis"]
    ports:
      - "${REDIS_PORT:-6379}:6379"
    volumes:
      - redis-data:/data
    networks:
      - acervus-net
    deploy:
      resources:
        limits:
          memory: 128M
          cpus: "0.5"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 3

  # ================================================================
  # Telegram Bot
  # ================================================================
  telegram-bot:
    <<: *common
    build:
      context: ./telegram-bot
      dockerfile: Dockerfile
    container_name: acervus-telegram
    profiles: ["full", "telegram"]
    environment:
      - API_URL=http://api:8000
      - TELEGRAM_BOT_TOKEN=${TELEGRAM_BOT_TOKEN}
    networks:
      - acervus-net
    depends_on:
      api:
        condition: service_healthy
    deploy:
      resources:
        limits:
          memory: 128M
          cpus: "0.25"

# ================================================================
# Volumes
# ================================================================
volumes:
  acervus-data:
    driver: local
    driver_opts:
      type: none
      o: bind
      device: ${DATA_PATH:-./data}
  acervus-models:
    driver: local
    driver_opts:
      type: none
      o: bind
      device: ${MODELS_PATH:-./models}
  opensearch-data:
    driver: local
  ollama-data:
    driver: local
  redis-data:
    driver: local

# ================================================================
# Networks
# ================================================================
networks:
  acervus-net:
    driver: bridge
    ipam:
      config:
        - subnet: 172.28.0.0/16
```

---

## 7. Hardware Recommendations

### Tier 1 - Minimum (8 GB RAM Mini-PC)

| Component | Allocation | Notes |
|---|---|---|
| OS + Docker | 1.5 GB | Linux minimal |
| OpenSearch | 1 GB heap | `OPENSEARCH_HEAP=512m`, limit 1.5G container |
| FastAPI + embedding | 1.5 GB | Use `multilingual-e5-base` (smaller) |
| Next.js | 256 MB | Or serve as static build from FastAPI |
| SQLite | ~0 MB | File-based, negligible |
| Buffer | ~3.7 GB | For document processing spikes |

**What to disable:**
- Ollama (use cloud LLM: OpenAI/Azure) -- `LLM_PROVIDER=openai`
- Redis (use in-process queue)
- OpenSearch Dashboards
- Telegram Bot (optional)

**Effective setup:** Cloud LLM + local embeddings + local OpenSearch. Good for ~1,000-5,000 documents.

### Tier 2 - Recommended (16 GB RAM NUC)

| Component | Allocation | Notes |
|---|---|---|
| OS + Docker | 2 GB | |
| OpenSearch | 2 GB heap | `OPENSEARCH_HEAP=1g`, limit 2.5G |
| Ollama (7B Q4) | 5 GB | llama3:8b or mistral:7b quantized |
| FastAPI + embedding | 2.5 GB | `multilingual-e5-large` |
| Next.js | 300 MB | Full SSR |
| Redis | 100 MB | Job queue enabled |
| Buffer | ~4 GB | |

**Full local stack.** Good for ~10,000-20,000 documents. Generation speed: ~5-10 tokens/sec (CPU only).

### Tier 3 - Optimal (32 GB+ with GPU)

| Component | Allocation | Notes |
|---|---|---|
| OS + Docker | 2 GB | |
| OpenSearch | 4 GB heap | |
| Ollama (13B+) | 10-16 GB | GPU offload via CUDA, 30-50 tok/sec |
| FastAPI + embedding | 3 GB | GPU-accelerated embeddings |
| All services | Full | All profiles enabled |
| Buffer | ~7 GB | |

**Production-grade.** Supports 50,000+ documents, multiple concurrent users, fast generation.

### CPU Recommendations

| Tier | CPU | Examples |
|---|---|---|
| Minimum | 4 cores / 8 threads | Intel N100, AMD Ryzen 3 |
| Recommended | 6+ cores / 12 threads | Intel i5-1340P, AMD Ryzen 5 7530U |
| Optimal | 8+ cores + GPU | Intel i7/i9 + NVIDIA RTX 3060+, AMD Ryzen 7 + GPU |

### Storage

- **Minimum:** 128 GB SSD (NVMe preferred)
- **Recommended:** 256 GB NVMe SSD
- Documents at ~1 MB average: 10,000 docs = ~10 GB raw + ~5 GB index

---

## 8. Security Architecture

### 8.1 TLS Termination

```
Internet/LAN
      │
      ▼
┌──────────────┐
│  Caddy /     │  ← Automatic HTTPS (Let's Encrypt or self-signed)
│  Traefik     │  ← Reverse proxy, handles TLS
│  (optional)  │
└──────┬───────┘
       │ HTTP (internal network only)
       ▼
┌──────────────┐
│  FastAPI     │
│  :8000       │
└──────────────┘
```

For on-premise LAN deployments, use Caddy with self-signed certificates or mTLS.

### 8.2 JWT Authentication Flow

```
┌────────┐         ┌─────────┐         ┌──────────┐
│ Client │         │ FastAPI │         │  SQLite  │
└───┬────┘         └────┬────┘         └────┬─────┘
    │  POST /auth/login │                   │
    │  {email, password}│                   │
    │──────────────────►│                   │
    │                   │  Verify bcrypt    │
    │                   │─────────────────►│
    │                   │  User record     │
    │                   │◄─────────────────│
    │                   │                   │
    │                   │  Generate JWT     │
    │                   │  (HS256, 30min)  │
    │  {access_token,   │                   │
    │   refresh_token}  │                   │
    │◄──────────────────│                   │
    │                   │                   │
    │  GET /api/chat    │                   │
    │  Authorization:   │                   │
    │  Bearer <token>   │                   │
    │──────────────────►│                   │
    │                   │  Verify + decode  │
    │                   │  Check role/perms │
    │  Response         │                   │
    │◄──────────────────│                   │
```

### 8.3 RBAC Model

```
Role            │ Documents          │ Chat/Search      │ Admin
────────────────┼────────────────────┼──────────────────┼──────────
admin           │ CRUD all           │ Full access      │ Full
lawyer          │ CRUD own + scoped  │ Full (scoped)    │ View audit
assistant       │ Create + Read      │ Full (scoped)    │ None
viewer          │ Read (scoped)      │ Read-only        │ None
```

Scope enforcement: Every query to OpenSearch includes a filter clause restricting results to documents the user has permission to access (based on `client_name` / `case_number` in their `permissions` rows).

### 8.4 Encryption at Rest

- **Database:** SQLite with SQLCipher extension (AES-256) or PostgreSQL with `pgcrypto`
- **Files:** Optional filesystem-level encryption (LUKS on Linux)
- **OpenSearch:** Encrypted storage via OS-level disk encryption
- **Secrets:** All sensitive env vars stored in `.env` file with `chmod 600`

### 8.5 Audit Trail

Every significant action is logged to `audit_logs`:

| Action | Details Logged |
|---|---|
| `auth.login` | success/failure, IP |
| `auth.logout` | IP |
| `document.upload` | document_id, filename, size |
| `document.delete` | document_id, filename |
| `chat.message` | conversation_id, query (truncated), sources used |
| `search.query` | query, result count, filters |
| `admin.user.create` | target user_id, role |
| `admin.user.update` | target user_id, fields changed |

Audit logs are append-only. Retention: configurable, default 1 year.

### 8.6 PII Redaction (Cloud Mode)

When `LLM_PROVIDER` is set to a cloud provider, the following pipeline applies BEFORE sending data to the API:

```
User Query + Context
        │
        ▼
┌───────────────────┐
│  PII Detector     │  ← presidio (Microsoft) or custom regex
│                   │
│  Detects:         │
│  - CPF/CNPJ       │
│  - Phone numbers  │
│  - Addresses      │
│  - Bank accounts  │
│  - OAB numbers    │
│  - Full names*    │
└───────┬───────────┘
        │
        ▼
┌───────────────────┐
│  PII Replacer     │  ← Replace with placeholders: [PESSOA_1], [CPF_1]
│                   │
│  Maintains map:   │
│  [PESSOA_1] →     │
│  "Maria Silva"    │
└───────┬───────────┘
        │
        ▼
  Send to Cloud LLM
        │
        ▼
┌───────────────────┐
│  PII Restorer     │  ← Replace placeholders back with real values
└───────────────────┘
        │
        ▼
  Response to User
```

*Note: Name detection is opt-in due to false positives.

### 8.7 LGPD Compliance Measures

| Requirement | Implementation |
|---|---|
| **Consent** | Terms of service acceptance on first login |
| **Data minimization** | Only index document content needed for search |
| **Right to deletion** | Admin can purge all data for a client/case |
| **Data portability** | Export endpoint for all user data (JSON) |
| **Breach notification** | Audit logs enable tracing of any unauthorized access |
| **DPO contact** | Configurable in system settings |
| **Data processing record** | Audit log serves as processing activity record |
| **On-premise advantage** | Data never leaves the firm's network (local mode) |

---

## 9. Environment Configuration

```bash
# =============================================================================
# .env.example - Acervus.ai Configuration
# Copy to .env and fill in required values
# =============================================================================

# -----------------------------------------------------------------------------
# General
# -----------------------------------------------------------------------------
APP_NAME=Acervus.ai
APP_VERSION=0.1.0
ENVIRONMENT=production          # production | development
LOG_LEVEL=info                  # debug | info | warning | error

# -----------------------------------------------------------------------------
# API Server
# -----------------------------------------------------------------------------
API_PORT=8000
API_WORKERS=2                   # Uvicorn workers (set to CPU cores for prod)
API_HOST=0.0.0.0

# -----------------------------------------------------------------------------
# Web Frontend
# -----------------------------------------------------------------------------
WEB_PORT=3000
NEXT_PUBLIC_API_URL=http://localhost:8000   # URL the browser uses to reach API

# -----------------------------------------------------------------------------
# Authentication
# -----------------------------------------------------------------------------
JWT_SECRET=CHANGE_ME_TO_A_RANDOM_64_CHAR_STRING    # REQUIRED - generate with: openssl rand -hex 32
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# Default admin account (created on first boot)
ADMIN_EMAIL=admin@acervus.local
ADMIN_PASSWORD=CHANGE_ME                            # REQUIRED - change immediately

# -----------------------------------------------------------------------------
# Database
# -----------------------------------------------------------------------------
DATABASE_URL=sqlite:///data/db/acervus.db
# For PostgreSQL (optional, higher resource usage):
# DATABASE_URL=postgresql://acervus:password@localhost:5432/acervus

# -----------------------------------------------------------------------------
# OpenSearch
# -----------------------------------------------------------------------------
OPENSEARCH_URL=http://opensearch:9200
OPENSEARCH_HEAP=512m            # Java heap: 512m for 8GB RAM, 1g for 16GB
OPENSEARCH_MEM_LIMIT=2G         # Container memory limit
OPENSEARCH_PORT=9200
OPENSEARCH_INDEX_PREFIX=acervus

# Hybrid search configuration
SEARCH_BM25_WEIGHT=0.4          # Weight for lexical search in RRF
SEARCH_KNN_WEIGHT=0.6           # Weight for semantic search in RRF
SEARCH_TOP_K=20                 # Candidates before reranking
SEARCH_RERANK_TOP_K=5           # Final results after reranking

# -----------------------------------------------------------------------------
# LLM Provider
# -----------------------------------------------------------------------------
LLM_PROVIDER=ollama             # ollama | openai | azure

# Ollama (local)
OLLAMA_URL=http://ollama:11434
OLLAMA_MODEL=llama3:8b-instruct
OLLAMA_PORT=11434
OLLAMA_MEM_LIMIT=8G             # Container memory limit

# OpenAI (cloud)
OPENAI_API_KEY=                 # sk-...
OPENAI_MODEL=gpt-4o-mini
OPENAI_MAX_TOKENS=2048

# Azure OpenAI (cloud)
AZURE_OPENAI_ENDPOINT=          # https://your-resource.openai.azure.com/
AZURE_OPENAI_KEY=
AZURE_OPENAI_DEPLOYMENT=        # Your deployment name
AZURE_OPENAI_API_VERSION=2024-02-01

# LLM Generation settings
LLM_TEMPERATURE=0.1             # Low temp for factual/legal responses
LLM_MAX_TOKENS=2048
LLM_CONTEXT_WINDOW=4096         # Max tokens for context (adjust per model)

# -----------------------------------------------------------------------------
# Embedding Provider
# -----------------------------------------------------------------------------
EMBEDDING_PROVIDER=local        # local | openai

# Local embedding
EMBEDDING_MODEL=intfloat/multilingual-e5-large
EMBEDDING_DIMENSION=1024
# For low-RAM systems, use:
# EMBEDDING_MODEL=intfloat/multilingual-e5-base
# EMBEDDING_DIMENSION=768

# OpenAI embedding (if EMBEDDING_PROVIDER=openai)
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
OPENAI_EMBEDDING_DIMENSION=1536

# -----------------------------------------------------------------------------
# Document Processing
# -----------------------------------------------------------------------------
CHUNK_SIZE=512                  # Tokens per chunk
CHUNK_OVERLAP=50                # Overlap between chunks in tokens
MAX_FILE_SIZE_MB=50             # Maximum upload file size
SUPPORTED_FORMATS=pdf,docx,doc,txt,rtf,odt
PROCESSING_WORKERS=2            # Concurrent document processing workers

# OCR settings (for scanned PDFs)
OCR_ENABLED=true
OCR_LANGUAGE=por                # Tesseract language code

# Docling / Unstructured
DOC_EXTRACTOR=docling           # docling | unstructured

# -----------------------------------------------------------------------------
# Reranking
# -----------------------------------------------------------------------------
RERANK_ENABLED=true
RERANK_MODEL=cross-encoder/ms-marco-MiniLM-L-6-v2
# For cloud reranking:
# RERANK_PROVIDER=cohere
# COHERE_API_KEY=

# -----------------------------------------------------------------------------
# PII Redaction (Cloud Mode)
# -----------------------------------------------------------------------------
PII_REDACTION_ENABLED=false     # Enable when using cloud LLM providers
PII_DETECT_NAMES=false          # Name detection has higher false positives
PII_DETECT_CPF=true
PII_DETECT_PHONE=true
PII_DETECT_ADDRESS=true
PII_DETECT_BANK=true

# -----------------------------------------------------------------------------
# Redis (Optional)
# -----------------------------------------------------------------------------
REDIS_URL=redis://redis:6379/0
REDIS_PORT=6379

# -----------------------------------------------------------------------------
# Telegram Bot (Optional)
# -----------------------------------------------------------------------------
TELEGRAM_BOT_TOKEN=             # Get from @BotFather
TELEGRAM_ALLOWED_USERS=         # Comma-separated Telegram user IDs (empty = all authenticated)

# -----------------------------------------------------------------------------
# Storage
# -----------------------------------------------------------------------------
DATA_PATH=./data                # Host path for document storage
MODELS_PATH=./models            # Host path for ML models cache

# Backup
BACKUP_ENABLED=true
BACKUP_CRON=0 2 * * *           # Daily at 2 AM
BACKUP_RETENTION_DAYS=30

# -----------------------------------------------------------------------------
# Monitoring (Optional)
# -----------------------------------------------------------------------------
SENTRY_DSN=                     # Sentry error tracking
ENABLE_METRICS=false            # Prometheus metrics at /metrics
```

---

## 10. Getting Started (Technical)

### Prerequisites

- Docker Engine 24+ and Docker Compose v2+
- 8 GB RAM minimum (16 GB recommended)
- 20 GB free disk space
- Linux (Ubuntu 22.04+ recommended), macOS, or Windows with WSL2

### Step 1 - Clone the Repository

```bash
git clone https://github.com/acervus-ai/acervus.git
cd acervus
```

### Step 2 - Configure Environment

```bash
# Copy the example config
cp .env.example .env

# Generate a secure JWT secret
JWT_SECRET=$(openssl rand -hex 32)
sed -i "s/CHANGE_ME_TO_A_RANDOM_64_CHAR_STRING/$JWT_SECRET/" .env

# Edit .env and set your admin password and LLM provider
nano .env
```

**Minimum changes required:**
1. `JWT_SECRET` - already generated above
2. `ADMIN_PASSWORD` - set a strong password
3. `LLM_PROVIDER` - choose `ollama` (local) or `openai` (cloud)
4. `OPENAI_API_KEY` - if using OpenAI

### Step 3 - Start Services

```bash
# Minimum setup (cloud LLM mode - 8GB RAM systems)
docker compose up -d

# Full setup with Ollama (16GB+ RAM)
docker compose --profile full up -d

# Development mode (includes OpenSearch Dashboards)
docker compose --profile dev --profile full up -d
```

**First boot will:**
1. Build API and Web containers (~3-5 minutes)
2. Start OpenSearch and wait for health check (~30-60 seconds)
3. Download embedding model on first API request (~500 MB)
4. Create default admin user from `ADMIN_EMAIL` / `ADMIN_PASSWORD`

If using Ollama, pull a model:
```bash
docker exec acervus-ollama ollama pull llama3:8b-instruct
# Wait for download (~4.7 GB)
```

### Step 4 - Access the UI

1. Open `http://localhost:3000` in your browser
2. Login with your `ADMIN_EMAIL` and `ADMIN_PASSWORD`
3. You should see the main chat interface

### Step 5 - Upload Your First Document

1. Navigate to **Documents** in the sidebar
2. Click **Upload**
3. Select a PDF file (e.g., a contract or court decision)
4. Fill in metadata:
   - Client name
   - Case number (optional)
   - Document type
   - Tags
5. Click **Upload**
6. Wait for status to change from `pending` → `processing` → `indexed`
7. Go to **Chat** and ask a question about the document

### Step 6 - Validation Checklist

Run these checks to confirm everything is working:

```bash
# 1. Check all services are healthy
docker compose ps

# 2. Verify API health
curl http://localhost:8000/api/health | python3 -m json.tool

# 3. Verify OpenSearch is running
curl http://localhost:9200/_cluster/health | python3 -m json.tool

# 4. Verify Ollama has model (if using local LLM)
curl http://localhost:11434/api/tags | python3 -m json.tool

# 5. Test authentication
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@acervus.local","password":"your-password"}'

# 6. Test document upload (with token from step 5)
curl -X POST http://localhost:8000/api/documents/upload \
  -H "Authorization: Bearer <token>" \
  -F "file=@test-document.pdf" \
  -F "client_name=Test" \
  -F "doc_type=outro"

# 7. Test search (after document is indexed)
curl -X POST http://localhost:8000/api/search \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"query":"test search","limit":5}'

# 8. Check logs for errors
docker compose logs api --tail 50
docker compose logs opensearch --tail 50
```

**Expected results:**
- [ ] All containers show `healthy` status
- [ ] `/api/health` returns all services `ok`
- [ ] Login returns JWT tokens
- [ ] Document upload returns `202 Accepted` with `pending` status
- [ ] Document status transitions to `indexed` within 1-2 minutes
- [ ] Search returns relevant chunks
- [ ] Chat returns answer with source citations
- [ ] No ERROR-level log entries

### Troubleshooting

| Issue | Solution |
|---|---|
| OpenSearch won't start | Increase `vm.max_map_count`: `sudo sysctl -w vm.max_map_count=262144` |
| Out of memory | Reduce `OPENSEARCH_HEAP`, switch to cloud LLM, use smaller embedding model |
| Ollama slow | Normal on CPU; consider GPU or switch to `LLM_PROVIDER=openai` |
| Document stuck in `processing` | Check `docker compose logs api`, verify Redis is running or in-process queue is active |
| Permission denied on `/data` | Run `sudo chown -R 1000:1000 ./data` |

---

## Appendix: Project Directory Structure

```
acervus/
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── alembic/                    # Database migrations
│   │   └── versions/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI app entry point
│   │   ├── config.py               # Pydantic Settings
│   │   ├── database.py             # SQLAlchemy setup
│   │   ├── models/                 # SQLAlchemy ORM models
│   │   │   ├── user.py
│   │   │   ├── document.py
│   │   │   ├── conversation.py
│   │   │   └── audit.py
│   │   ├── schemas/                # Pydantic request/response schemas
│   │   │   ├── auth.py
│   │   │   ├── chat.py
│   │   │   ├── document.py
│   │   │   └── search.py
│   │   ├── routers/                # API route handlers
│   │   │   ├── auth.py
│   │   │   ├── chat.py
│   │   │   ├── documents.py
│   │   │   ├── search.py
│   │   │   ├── admin.py
│   │   │   └── health.py
│   │   ├── services/               # Business logic
│   │   │   ├── auth_service.py
│   │   │   ├── document_service.py
│   │   │   ├── search_service.py
│   │   │   └── chat_service.py
│   │   ├── rag/                    # RAG pipeline
│   │   │   ├── pipeline.py         # Main orchestrator
│   │   │   ├── query_rewriter.py
│   │   │   ├── retriever.py        # Hybrid search
│   │   │   ├── reranker.py
│   │   │   ├── context_builder.py
│   │   │   ├── generator.py        # LLM interaction
│   │   │   └── pii_redactor.py
│   │   ├── processing/             # Document ingestion
│   │   │   ├── extractor.py        # Docling/Unstructured
│   │   │   ├── chunker.py
│   │   │   ├── embedder.py
│   │   │   └── indexer.py          # OpenSearch indexing
│   │   ├── llm/                    # LLM providers
│   │   │   ├── router.py
│   │   │   ├── ollama_client.py
│   │   │   ├── openai_client.py
│   │   │   └── azure_client.py
│   │   └── middleware/
│   │       ├── auth.py             # JWT middleware
│   │       ├── rbac.py             # Permission checks
│   │       └── audit.py            # Audit logging
│   └── tests/
│       ├── test_auth.py
│       ├── test_documents.py
│       ├── test_rag.py
│       └── test_search.py
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── next.config.js
│   ├── tailwind.config.ts
│   └── src/
│       ├── app/
│       │   ├── layout.tsx
│       │   ├── page.tsx
│       │   ├── login/
│       │   ├── chat/
│       │   ├── documents/
│       │   └── admin/
│       ├── components/
│       │   ├── ui/                 # shadcn/ui components
│       │   ├── chat/
│       │   ├── documents/
│       │   └── layout/
│       ├── lib/
│       │   ├── api.ts              # API client
│       │   ├── auth.ts             # Auth helpers
│       │   └── utils.ts
│       └── hooks/
│           ├── useChat.ts
│           └── useDocuments.ts
├── telegram-bot/
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── bot/
│       ├── __init__.py
│       ├── main.py
│       └── handlers/
├── docker-compose.yml
├── .env.example
├── Makefile                        # Convenience commands
└── docs/
    └── architecture/
        └── ARCHITECTURE.md         # This file
```
