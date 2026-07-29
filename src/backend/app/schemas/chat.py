"""Chat schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class SearchFilters(BaseModel):
    client_name: str | None = Field(default=None, max_length=255)
    case_number: str | None = Field(default=None, max_length=100)
    doc_type: str | None = Field(default=None, max_length=100)
    tags: list[str] | None = None
    date_from: str | None = Field(default=None, max_length=20)
    date_to: str | None = Field(default=None, max_length=20)


class ChatMessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)
    conversation_id: int | None = None
    mode: str = "qa"  # "qa", "summary", "draft", "checklist"
    filters: SearchFilters | None = None
    # IDs of documents attached inline to this message. When present, chunks
    # from these documents are boosted into the RAG context (deduplicated with
    # the standard hybrid search results). Request-level only — not persisted.
    attached_document_ids: list[int] | None = None


class SourceCitation(BaseModel):
    document_id: int
    document_name: str
    page_number: int | None = None
    snippet: str
    relevance_score: float


class ToolResult(BaseModel):
    """Resultado da execução de uma tool pelo LLM (ex: cálculo execução penal)."""

    tool_name: str
    status: str  # "ok" | "error"
    payload: dict | None = None  # estrutura específica da tool (ex: ResultadoExecucao)
    error: str | None = None
    arguments: dict | None = None  # args com que o LLM chamou a tool
    tool_call_id: str | None = None


class ChatMessageResponse(BaseModel):
    conversation_id: int
    message_id: int
    response: str
    sources: list[SourceCitation]
    tool_results: list[ToolResult] = Field(default_factory=list)
    mode: str
    has_sufficient_context: bool


class ConversationSummary(BaseModel):
    id: int
    title: str
    last_message_preview: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ConversationListResponse(BaseModel):
    conversations: list[ConversationSummary]


class MessageResponse(BaseModel):
    id: int
    role: str  # "user" or "assistant"
    content: str
    sources: list[SourceCitation] | None = None
    tool_results: list[ToolResult] | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ConversationResponse(BaseModel):
    id: int
    title: str
    messages: list[MessageResponse]
