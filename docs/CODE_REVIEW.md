# Code Review -- Acervus.ai MVP

Date: 2026-04-12
Reviewer: Senior Code Review Agent

---

## Executive Summary

Acervus.ai is a well-structured MVP for an on-premise RAG system targeting law firms. The codebase demonstrates solid architectural decisions (FastAPI + Next.js 14 + OpenSearch hybrid search), clean project layout, and good separation between frontend/backend/bot. The code quality is generally above average for an MVP.

**However, there are several critical issues that MUST be addressed before any production or pilot deployment**, primarily around security (open registration, unprotected admin endpoints, credential exposure in Telegram), missing authorization boundaries on documents, and a race condition in the ingestion pipeline.

**Maturity Level:** Early MVP -- functional for demos but not production-ready.

**Top 3 Critical Issues:**
1. **Open user registration** -- anyone can create accounts with any role, including `admin` (no access control on `/api/auth/register`)
2. **No document-level access control** -- any authenticated user can view/modify any document or conversation
3. **Telegram bot exposes credentials in chat history** -- `/login` command sends plaintext credentials that may persist in Telegram servers

---

## Critical Issues (Must Fix Before Production)

### C1. Open Registration Endpoint Allows Privilege Escalation

**File:** `src/backend/app/routes/auth.py:68-83`
**Description:** The `/api/auth/register` endpoint is completely unprotected. Any anonymous user can register an account with `role: "admin"`, gaining full administrative access.
**Impact:** Complete system compromise. An attacker can create an admin account and access all documents, users, and audit logs.
**Suggested Fix:** Either (a) remove the register endpoint and require admin-only user creation, or (b) add admin-only authorization to the register endpoint, or (c) at minimum ignore the `role` field from user input and default to `"lawyer"`.

```python
# Current (vulnerable):
@router.post("/register", response_model=UserResponse, status_code=201)
async def register(user_data: UserCreate):
    # ... anyone can set role to "admin"

# Fix: require admin authentication
@router.post("/register", response_model=UserResponse, status_code=201)
async def register(user_data: UserCreate, admin=Depends(require_admin)):
    # Force role to non-admin or validate
```

### C2. No Document-Level Authorization (IDOR Vulnerability)

**File:** `src/backend/app/routes/documents.py:112-119`
**Description:** The `GET /api/documents/{document_id}` and `PATCH /api/documents/{document_id}/metadata` endpoints do not verify that the requesting user has permission to access the document. Any authenticated user can view or modify any document by guessing/iterating IDs.
**Impact:** Data breach -- lawyers from different clients/cases can access each other's confidential documents. Critical LGPD violation for a law firm tool.
**Suggested Fix:** Add user/permission checks. At minimum, filter by `uploaded_by` or implement the `Permission` model already defined in the database.

```python
# Current (vulnerable):
doc = await get_document_by_id(document_id)

# Fix:
doc = await get_document_by_id(document_id)
if not doc:
    raise HTTPException(status_code=404)
if doc.uploaded_by != user.id and user.role != "admin":
    raise HTTPException(status_code=403, detail="Acesso negado")
```

### C3. No Conversation Authorization Check

**File:** `src/backend/app/services/rag.py:142-148`
**Description:** When `process_query` receives a `conversation_id`, it creates messages in that conversation without verifying the conversation belongs to the requesting user. An attacker can inject messages into another user's conversation.
**Impact:** Data tampering and potential information leakage across users.
**Suggested Fix:** Validate conversation ownership before adding messages.

### C4. Telegram Bot Credential Exposure

**File:** `src/bot/bot/main.py:47-75`
**Description:** The `/login email password` command sends credentials as plaintext in the Telegram chat. While the bot attempts to delete the message (line 71), this is a race condition -- Telegram servers retain message history, and deletion may fail. The credentials are also stored in `_sessions` dict in memory with no encryption.
**Impact:** Credential exposure via Telegram chat history; session tokens persist only in-memory (lost on restart).
**Suggested Fix:** Implement a token-based login flow (e.g., generate a one-time link from the web UI) instead of sending passwords via Telegram.

### C5. Default Secrets in Configuration

**File:** `src/backend/app/config.py:11,48`
**Description:** `app_secret_key` defaults to `"change-me"` and `jwt_secret` defaults to `"change-me"`. If operators deploy without setting environment variables, the system runs with known/guessable secrets.
**Impact:** JWT forgery -- anyone can craft valid admin tokens.
**Suggested Fix:** Raise an error on startup if secrets are still at default values in non-development environments.

```python
if settings.app_env != "development" and settings.jwt_secret == "change-me":
    raise RuntimeError("JWT_SECRET must be changed in production")
```

### C6. Missing DELETE Endpoint but Frontend Calls It

**File:** `src/frontend/src/hooks/use-documents.ts:150-152`
**Description:** The frontend's `deleteDocument` calls `DELETE /api/documents/{docId}`, but this endpoint does not exist in the backend routes. The backend only defines GET, POST (upload), and PATCH for documents.
**Impact:** Delete functionality is completely broken -- the frontend will receive a 404/405 error.
**Suggested Fix:** Implement the delete endpoint in `src/backend/app/routes/documents.py`, including cleanup of the file from disk and chunks from OpenSearch.

---

## High Priority Issues

### H1. SQL Injection via `ilike` Search

**File:** `src/backend/app/services/database.py:117`
**Description:** The `search_query` parameter is interpolated into an `ilike` pattern without escaping SQL wildcard characters (`%`, `_`). While SQLAlchemy parameterizes the query (preventing classic SQL injection), a user can craft searches with `%` and `_` to match unintended patterns.
**Impact:** Information disclosure through wildcard manipulation. Low severity but worth fixing.
**Suggested Fix:** Escape `%` and `_` in the user input before passing to `ilike`.

### H2. Entire File Read into Memory for Uploads

**File:** `src/backend/app/routes/documents.py:39`
**Description:** `content = await file.read()` reads the entire uploaded file into memory. With `MAX_FILE_SIZE_MB=100` and `MAX_CONCURRENT_INDEXING=2`, two simultaneous 100MB uploads consume 200MB+ of the 2GB container memory limit.
**Impact:** Memory exhaustion, potential OOM kills.
**Suggested Fix:** Stream the file to disk using chunked reads:

```python
async with aiofiles.open(upload_path, 'wb') as f:
    while chunk := await file.read(8192):
        await f.write(chunk)
```

### H3. Background Task Fire-and-Forget with No Error Recovery

**File:** `src/backend/app/services/ingestion.py:21`
**Description:** `asyncio.create_task(_process_document(document_id))` creates a background task with no reference tracking. If the task raises an unhandled exception (unlikely given the try/except, but possible), it will be silently lost. Additionally, the `_processing_queue` is never consumed -- documents are queued but processing happens via `create_task` directly.
**Impact:** Dead code (`_processing_queue`); potential for orphaned tasks. If the server restarts mid-processing, documents stay in "processing" status permanently.
**Suggested Fix:** Remove the unused queue or implement proper queue consumption. Add a startup recovery that resets "processing" documents back to "pending".

### H4. Uvicorn with Multiple Workers + SQLite = Corruption Risk

**File:** `src/backend/Dockerfile:27`
**Description:** The Dockerfile runs `uvicorn ... --workers 2` with SQLite as the database. SQLite does not handle concurrent writes from multiple processes well, especially with async I/O. This will cause `database is locked` errors under load.
**Impact:** Data corruption or lost writes under concurrent usage.
**Suggested Fix:** Use `--workers 1` with SQLite, or switch to PostgreSQL for multi-worker deployments.

### H5. No Rate Limiting on Authentication

**File:** `src/backend/app/routes/auth.py:49-65`
**Description:** The login endpoint has no rate limiting. An attacker can brute-force passwords without restriction.
**Impact:** Account compromise via brute force.
**Suggested Fix:** Add rate limiting middleware (e.g., `slowapi`) or implement account lockout after N failed attempts.

### H6. CORS Configuration Too Permissive in Headers

**File:** `src/backend/app/main.py:35-41`
**Description:** While `allow_origins` is correctly restricted to `frontend_url`, `allow_methods=["*"]` and `allow_headers=["*"]` are overly broad.
**Impact:** Low risk given origin restriction, but violates principle of least privilege.
**Suggested Fix:** Explicitly list needed methods (`GET, POST, PATCH, DELETE, OPTIONS`) and headers (`Authorization, Content-Type`).

### H7. Streaming Endpoint Sends Auth Token via SSE POST but Frontend Uses GET EventSource

**File:** `src/frontend/src/lib/api.ts:161-172` vs `src/frontend/src/hooks/use-event-source.ts:44-53`
**Description:** `api.ts` has a `sendMessageStream` function that uses native `EventSource` (GET-only, token in query string), but the actual `use-chat.ts` hook correctly uses the `use-event-source.ts` hook which does a POST with fetch + ReadableStream. The `sendMessageStream` function in `api.ts` is dead code but reveals an architectural confusion. More importantly, the dead code function puts the JWT token as a query parameter (`params.set('token', token)`), which would be logged in server access logs.
**Impact:** Dead code that could be accidentally used, exposing tokens in URLs/logs.
**Suggested Fix:** Remove the dead `sendMessageStream` function from `api.ts`.

### H8. Frontend-Backend Type Mismatches

**File:** `src/frontend/src/lib/api.ts:115-149` vs `src/backend/app/schemas/chat.py`
**Description:** Multiple type mismatches between frontend interfaces and backend schemas:
- Frontend `Conversation.id` is `string`, backend returns `int`
- Frontend `Source` has `title` and `chunk` fields, backend `SourceCitation` has `document_name` and `snippet`
- Frontend `SendMessageData.conversation_id` is `string`, backend expects `int | None`
- Frontend `Document` interface has `title`, `category`, `uploaded_at` fields that don't exist in backend response

**Impact:** Runtime errors when frontend tries to access non-existent fields; data displayed as `undefined`.
**Suggested Fix:** Align frontend TypeScript interfaces with backend Pydantic schemas. The `use-chat.ts` and `use-documents.ts` types are more correct than the `api.ts` types -- consolidate and remove duplicates.

### H9. Chat Mode Mismatch Between Frontend and Backend

**File:** `src/frontend/src/hooks/use-chat.ts:33` vs `src/backend/app/services/rag.py:32-37`
**Description:** Frontend defines modes as `'qa' | 'resumo' | 'minuta' | 'checklist'`, but backend expects `'qa' | 'summary' | 'draft' | 'checklist'`. When user selects "Resumo" on frontend, it sends `mode: "resumo"` which the backend doesn't recognize, falling back to `"qa"`.
**Impact:** Summary and Draft modes are silently broken -- users get Q&A responses instead.
**Suggested Fix:** Either align the mode strings or add a mapping layer.

---

## Medium Priority Issues

### M1. OpenSearch Hybrid Search Requires Neural Search Plugin

**File:** `src/backend/app/services/opensearch.py:139-155`
**Description:** The `hybrid` query type requires the OpenSearch Neural Search plugin and a search pipeline to be configured. The default OpenSearch 2.12.0 Docker image does not have this configured out of the box. The query will fail with an error.
**Impact:** Hybrid search is broken; falls back to text-only search only when `query_embedding` is None, but `process_query` always provides an embedding.
**Suggested Fix:** Either (a) configure a normalization search pipeline in `ensure_indexes()`, or (b) implement hybrid search manually by running two separate queries and merging results with score normalization.

### M2. Embedding Model Loaded on Every Worker Process

**File:** `src/backend/app/services/embeddings.py:5-13`
**Description:** The `_local_model` global is per-process. With `--workers 2`, the multilingual-e5-large model (~2.2GB) is loaded twice, consuming ~4.4GB RAM. The container only has 2GB allocated.
**Impact:** OOM kill on startup when using local embeddings with multiple workers.
**Suggested Fix:** Use `--workers 1` for local embedding mode, or implement a shared embedding service.

### M3. No Audit Logging

**File:** `src/backend/app/services/database.py` (entire file)
**Description:** The `AuditLog` model is defined but never used. No actions (login, upload, query, document access) are logged to the audit trail.
**Impact:** The admin audit tab will always be empty. Critical for LGPD compliance -- law firms must track who accessed what documents.
**Suggested Fix:** Add audit log entries for login, document upload, document access, search queries, and admin actions.

### M4. OCR Loads All PDF Pages into Memory Simultaneously

**File:** `src/backend/app/services/ingestion.py:162`
**Description:** `convert_from_path(file_path)` converts ALL pages of a PDF to images at once. A 500-page scanned PDF at 300 DPI would consume ~15GB of RAM.
**Impact:** OOM kill on large scanned documents.
**Suggested Fix:** Use `convert_from_path` with `first_page` and `last_page` parameters to process in batches.

### M5. OpenSearch Client Not Using Authentication

**File:** `src/backend/app/services/opensearch.py:10-18`
**Description:** The client is created without `http_auth` even though `OPENSEARCH_USER` and `OPENSEARCH_PASSWORD` are configured. This works because the Docker Compose disables security, but if security is later enabled, the connection will fail silently.
**Impact:** Configuration mismatch; won't work with secured OpenSearch clusters.
**Suggested Fix:** Pass `http_auth=(settings.opensearch_user, settings.opensearch_password)` to the client constructor.

### M6. `start-dev.sh` Hardcodes Admin Password in OpenSearch

**File:** `start-dev.sh:26`
**Description:** The script passes `OPENSEARCH_INITIAL_ADMIN_PASSWORD=Acervus@2026!` as a hardcoded password in a shell script.
**Impact:** Credential in source code.
**Suggested Fix:** Remove or reference from `.env`.

### M7. Health Check Does Not Verify Critical Dependencies

**File:** `src/backend/app/routes/health.py:8-15`
**Description:** The health check returns "healthy" without checking OpenSearch or database connectivity. Docker Compose and load balancers use this endpoint to determine if the service is ready.
**Impact:** Docker may route traffic to a container that can't actually serve requests.
**Suggested Fix:** Check database and OpenSearch connectivity, or create separate `/health` (basic) and `/health/ready` (deep) endpoints.

### M8. Missing Input Validation on Chat Messages

**File:** `src/backend/app/schemas/chat.py:17-21`
**Description:** `ChatMessageRequest.message` has no length validation. An extremely long message could cause expensive embedding computation and LLM calls.
**Impact:** Resource exhaustion via oversized queries.
**Suggested Fix:** Add `min_length=1, max_length=10000` to the message field.

### M9. UserCreate Schema Allows Arbitrary Role Values

**File:** `src/backend/app/schemas/auth.py:6-10`
**Description:** The `role` field accepts any string. Combined with C1 (open registration), this allows creating users with arbitrary roles.
**Impact:** Bypasses role-based access control.
**Suggested Fix:** Use a Literal type or enum: `role: Literal["lawyer", "paralegal"] = "lawyer"`.

### M10. Streaming Response Does Not Save Messages to Database

**File:** `src/backend/app/services/rag.py:173-225`
**Description:** `process_query_stream` sends streamed responses but never saves the user message, assistant response, or conversation to the database (unlike `process_query` which does at lines 137-170).
**Impact:** Streamed conversations are lost -- they won't appear in conversation history on page reload.
**Suggested Fix:** Save messages after streaming completes, similar to the non-streaming `process_query`.

### M11. File Extension Validation Bypassable via Filename

**File:** `src/backend/app/routes/documents.py:31`
**Description:** Extension is extracted with `file.filename.rsplit(".", 1)[-1]`. If the filename has no dot, `ext` equals the full filename and the check fails gracefully. However, `file.content_type` (MIME type) is not validated, only the extension. An attacker could upload a malicious file renamed to `.pdf`.
**Impact:** Potential for serving malicious files if download is ever implemented.
**Suggested Fix:** Also validate MIME type using `python-magic` (already in requirements) to verify actual file content.

---

## Low Priority / Suggestions

### L1. Hardcoded Color Values in Document Components

**File:** Multiple files in `src/frontend/src/components/documents/` and `src/frontend/src/app/(app)/documents/page.tsx`
**Description:** Many components use hardcoded hex colors like `#0B1F3A`, `#C8A24A`, `#64748B` instead of the Tailwind theme classes (`text-brand-navy`, `text-brand-gold`, `text-content-tertiary`) that are properly configured in `tailwind.config.ts`.
**Impact:** Inconsistency if brand colors change; harder to maintain.
**Suggested Fix:** Replace hex values with Tailwind theme classes consistently.

### L2. Unused `_processing_queue` in Ingestion

**File:** `src/backend/app/services/ingestion.py:14`
**Description:** `_processing_queue: asyncio.Queue` is created and populated but never consumed.
**Impact:** Dead code.

### L3. Duplicate Type Definitions for Frontend

**File:** `src/frontend/src/lib/api.ts` vs `src/frontend/src/hooks/use-chat.ts` and `use-documents.ts`
**Description:** Types like `Conversation`, `Source`, `Document` are defined in both `api.ts` and the hooks with different shapes.
**Impact:** Confusion about which types to use; the `api.ts` types are stale/incorrect.

### L4. Missing `odt` in Frontend Upload Accepted Types

**File:** `src/frontend/src/components/documents/upload-modal.tsx:14-22`
**Description:** Backend accepts `.odt` files (`ALLOWED_EXTENSIONS` in documents.py), but the frontend's `ACCEPTED_TYPES` and `ACCEPTED_EXTENSIONS` arrays don't include ODT.
**Impact:** Users can't upload ODT files from the UI even though the backend supports it.

### L5. Password Minimum Length Not Enforced

**File:** `src/backend/app/schemas/auth.py:9`
**Description:** `password: str` has no minimum length validation. Weak passwords are allowed.
**Suggested Fix:** Add `min_length=8` and consider complexity requirements.

### L6. `last_message_preview` Not Populated

**File:** `src/backend/app/services/database.py:136-143`
**Description:** `ConversationSummary` schema expects `last_message_preview` but the `get_user_conversations` query returns raw `Conversation` objects which don't have this field.
**Impact:** Conversation list shows no preview text.

### L7. Missing `error_message` in Backend Document Response Schema

**File:** `src/backend/app/schemas/documents.py:8-24`
**Description:** `DocumentResponse` does not include `error_message`, but the frontend's `DocumentItem` type expects it and displays it in the detail panel.
**Impact:** Error messages for failed document processing are never shown in the UI.

### L8. Frontend Auth Uses `localStorage` -- XSS Vulnerable

**File:** `src/frontend/src/lib/auth.tsx:70`
**Description:** JWT tokens are stored in `localStorage`, which is accessible to any JavaScript running on the page. If an XSS vulnerability exists, tokens can be stolen.
**Impact:** Token theft via XSS.
**Suggested Fix:** Use `httpOnly` cookies for token storage (requires backend changes).

### L9. No CSRF Protection

**File:** `src/backend/app/main.py`
**Description:** The API uses Bearer token auth which is inherently CSRF-resistant for API calls, but the login endpoint uses form data which could be targeted.
**Impact:** Low risk given Bearer token usage, but the cookie set in `auth.tsx:127` could be exploited.

### L10. Missing Database Migration Strategy

**File:** `src/backend/requirements.txt:16` (alembic is listed)
**Description:** Alembic is in requirements but no migration files or `alembic.ini` exist. Schema changes will require dropping and recreating the database.
**Impact:** Data loss during schema evolution.

### L11. OpenSearch Security Disabled in Docker Compose

**File:** `docker-compose.yml:76`
**Description:** `plugins.security.disabled=true` disables all OpenSearch security. Anyone with network access to port 9200 can read all indexed documents.
**Impact:** Data exposure if port is accessible.
**Suggested Fix:** Bind to `127.0.0.1` or use Docker network isolation only (already partially done with `acervus-net`). Remove the `ports` mapping for OpenSearch in production.

### L12. `AuthProvider` Wraps Server Layout

**File:** `src/frontend/src/app/layout.tsx:17-28`
**Description:** `AuthProvider` is a client component wrapping the entire app, including the root layout. This forces the entire app to be client-rendered.
**Impact:** Loses benefits of Next.js server components for the root layout.
**Suggested Fix:** Move `AuthProvider` to the `(app)/layout.tsx` or use a separate client boundary.

---

## Security Assessment

| Issue | Severity | CVSS Est. | Status |
|-------|----------|-----------|--------|
| Open registration with admin role | **Critical** | 9.8 | Must fix |
| No document authorization (IDOR) | **Critical** | 8.6 | Must fix |
| Conversation injection | **High** | 7.5 | Must fix |
| Default JWT secret | **Critical** | 9.1 | Must fix |
| Telegram credential exposure | **High** | 7.2 | Must fix |
| No rate limiting on login | **High** | 7.0 | Should fix |
| JWT in localStorage (XSS risk) | **Medium** | 5.4 | Should fix |
| OpenSearch security disabled | **Medium** | 5.0 | Fix for prod |
| SQL wildcard injection | **Low** | 3.1 | Nice to have |
| No CSRF on login form | **Low** | 2.0 | Nice to have |
| Hardcoded password in start script | **Low** | 2.0 | Should fix |
| Missing Content-Security-Policy | **Low** | 2.0 | Should add |

**LGPD Compliance Gaps:**
1. No audit trail (model exists but unused)
2. No document access logging
3. No data export/deletion capability for data subjects
4. No PII redaction implemented (flag exists but no code)
5. No document-level access control

---

## Architecture Notes

**Strengths:**
- Clean separation: backend (FastAPI), frontend (Next.js), bot (standalone)
- Good use of Docker Compose profiles for optional services
- Hybrid search approach (BM25 + kNN) is the right architecture for legal documents
- Anti-hallucination system prompt with citation requirements is well-designed
- E5 model with proper `query:` / `passage:` prefixes shows understanding of the embedding model

**Concerns:**
1. **SQLite for multi-user production** -- must migrate to PostgreSQL before pilot. The Dockerfile already uses 2 workers which will cause SQLite lock contention.
2. **In-process document queue** -- documents in "processing" status will be stuck forever after a restart. Need either a persistent queue (Redis) or a recovery mechanism.
3. **Global mutable state** -- `_local_model`, `_client`, `_processing_queue` are module-level globals that don't work well with multiple workers or testing.
4. **No service layer abstraction** -- routes import directly from service modules via inline imports. Consider dependency injection for testability.
5. **No test infrastructure** -- zero test files. For a legal system where accuracy matters, this is concerning.
6. **Frontend state management** -- each page manages its own state with hooks, which is fine for MVP but will become unwieldy. Consider a lightweight state library or React Query for data fetching.

**Recommendations for v1.0:**
- PostgreSQL as primary database
- Redis for task queue (document processing)
- Proper RBAC with the existing `Permission` model
- Alembic migrations
- Integration tests for RAG pipeline
- Rate limiting middleware

---

## Positive Highlights

1. **Well-designed system prompt** (`rag.py:12-30`) -- The anti-hallucination instructions with mandatory citations are exactly right for a legal tool. The fallback behavior when context is insufficient is thoughtful.

2. **Good Docker Compose setup** -- Resource limits, health checks, restart policies, profiles for optional services, proper dependency ordering. This is above average for an MVP.

3. **Clean Pydantic schemas** -- Backend schemas are well-defined with proper types and `from_attributes` config for ORM compatibility.

4. **Thoughtful frontend UI** -- The sources panel, inline citation rendering, streaming indicator, and document processing timeline show product thinking. The design system with consistent brand colors in Tailwind config is professional.

5. **Proper embedding usage** -- E5 model with `query:` and `passage:` prefixes, normalized embeddings, and cosine similarity. This shows understanding of the embedding model requirements.

6. **SSE streaming implementation** -- The `use-event-source.ts` hook with proper ReadableStream parsing, abort controller cleanup, and reconnection handling is well-implemented.

7. **Security headers in middleware** -- X-Frame-Options and X-Content-Type-Options are set, showing security awareness.

8. **File deduplication** -- SHA-256 hashing for upload deduplication prevents redundant storage.

9. **Accessible UI components** -- The Modal component has focus trap, escape key handling, and ARIA attributes. The Input component has proper label/error association.

---

## Metrics

| Metric | Count |
|--------|-------|
| Total files reviewed | 67 |
| Critical issues | 6 |
| High priority | 9 |
| Medium priority | 11 |
| Low priority | 12 |
| Backend Python files | 18 |
| Frontend TypeScript files | 30 |
| Bot Python files | 2 |
| Infrastructure files | 7 |
| Lines of backend code | ~850 |
| Lines of frontend code | ~3,200 |
