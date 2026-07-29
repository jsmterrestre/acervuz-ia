"""Search endpoints."""

from fastapi import APIRouter, Depends, Query

from app.routes.auth import get_current_user
from app.schemas.search import SearchRequest, SearchResponse

router = APIRouter()


@router.post("", response_model=SearchResponse)
async def search_documents(request: SearchRequest, user=Depends(get_current_user)):
    """Hybrid search across the document collection."""
    from app.services.opensearch import hybrid_search

    results = await hybrid_search(
        query=request.query,
        filters=request.filters,
        top_k=request.top_k,
        user_id=user.id,
    )
    return results
