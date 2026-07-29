"""Document schemas."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_hash: str
    size: int
    mime_type: str | None
    status: str  # "pending", "processing", "indexed", "error"
    uploaded_by: int
    client_name: str | None = None
    case_number: str | None = None
    doc_type: str | None = None
    tags: list[str] = []
    chunk_count: int = 0
    created_at: datetime
    indexed_at: datetime | None = None

    model_config = {"from_attributes": True}


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]
    total: int
    page: int
    per_page: int


class DocumentMetadataUpdate(BaseModel):
    client_name: str | None = Field(default=None, max_length=255)
    case_number: str | None = Field(default=None, max_length=100)
    doc_type: str | None = Field(default=None, max_length=100)
    tags: list[str] | None = Field(default=None, max_length=20)

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, v: list[str] | None) -> list[str] | None:
        if v is not None:
            for tag in v:
                if len(tag) > 50:
                    raise ValueError("Each tag must be at most 50 characters")
        return v
