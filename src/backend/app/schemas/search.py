"""Search schemas."""

from pydantic import BaseModel

from app.schemas.chat import SearchFilters


class SearchRequest(BaseModel):
    query: str
    filters: SearchFilters | None = None
    top_k: int = 10


class SearchResult(BaseModel):
    document_id: int
    document_name: str
    chunk_content: str
    page_number: int | None = None
    score: float
    metadata: dict = {}


class SearchResponse(BaseModel):
    results: list[SearchResult]
    total: int
    query: str
