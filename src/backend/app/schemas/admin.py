"""Admin schemas."""

from datetime import datetime

from pydantic import BaseModel

from app.schemas.auth import UserResponse


class UserListResponse(BaseModel):
    users: list[UserResponse]
    total: int


class AuditLogEntry(BaseModel):
    id: int
    user_id: int
    user_name: str | None = None
    action: str
    details: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AuditLogListResponse(BaseModel):
    logs: list[AuditLogEntry]
    total: int


class SystemStatus(BaseModel):
    status: str
    opensearch_connected: bool
    llm_available: bool
    total_documents: int
    indexed_documents: int
    pending_documents: int
    storage_used_mb: float
    last_indexing_at: datetime | None = None
