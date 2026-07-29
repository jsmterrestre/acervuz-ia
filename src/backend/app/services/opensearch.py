"""OpenSearch service - vector and text search."""

from opensearchpy import AsyncOpenSearch

from app.config import settings

_client: AsyncOpenSearch | None = None


def get_client() -> AsyncOpenSearch:
    global _client
    if _client is None:
        _client = AsyncOpenSearch(
            hosts=[{"host": settings.opensearch_host, "port": settings.opensearch_port}],
            use_ssl=False,
            verify_certs=False,
        )
    return _client


async def close_client():
    global _client
    if _client is not None:
        await _client.close()
        _client = None


CHUNKS_INDEX = f"{settings.opensearch_index_prefix}_chunks"

CHUNKS_MAPPING = {
    "settings": {
        "index": {
            "knn": True,
            "number_of_shards": 1,
            "number_of_replicas": 0,
        }
    },
    "mappings": {
        "properties": {
            "document_id": {"type": "integer"},
            "document_name": {"type": "keyword"},
            "content": {"type": "text", "analyzer": "portuguese"},
            "page_number": {"type": "integer"},
            "position": {"type": "integer"},
            "client_name": {"type": "keyword"},
            "case_number": {"type": "keyword"},
            "doc_type": {"type": "keyword"},
            "tags": {"type": "keyword"},
            "embedding": {
                "type": "knn_vector",
                "dimension": 1024,  # multilingual-e5-large dimension
                "method": {
                    "name": "hnsw",
                    "space_type": "cosinesimil",
                    "engine": "lucene",
                    "parameters": {"ef_construction": 128, "m": 16},
                },
            },
            "created_at": {"type": "date"},
        }
    },
}


HYBRID_SEARCH_PIPELINE = "hybrid-search-pipeline"

HYBRID_PIPELINE_BODY = {
    "description": "Hybrid search pipeline for acervuz.ia",
    "phase_results_processors": [
        {
            "normalization-processor": {
                "normalization": {"technique": "min_max"},
                "combination": {
                    "technique": "arithmetic_mean",
                    "parameters": {"weights": [0.3, 0.7]},
                },
            }
        }
    ],
}


async def ensure_indexes():
    """Create OpenSearch indexes and search pipelines if they don't exist."""
    client = get_client()
    try:
        exists = await client.indices.exists(index=CHUNKS_INDEX)
        if not exists:
            await client.indices.create(index=CHUNKS_INDEX, body=CHUNKS_MAPPING)
    except Exception:
        # OpenSearch might not be available yet during first startup
        pass

    # Create hybrid search pipeline
    try:
        await client.transport.perform_request(
            "PUT",
            f"/_search/pipeline/{HYBRID_SEARCH_PIPELINE}",
            body=HYBRID_PIPELINE_BODY,
        )
    except Exception:
        # Pipeline creation may fail if OpenSearch doesn't support it yet
        pass


async def index_chunk(
    chunk_id: int,
    document_id: int,
    document_name: str,
    content: str,
    embedding: list[float],
    page_number: int | None = None,
    position: int = 0,
    client_name: str | None = None,
    case_number: str | None = None,
    doc_type: str | None = None,
    tags: list[str] | None = None,
):
    """Index a document chunk with its embedding."""
    client = get_client()
    body = {
        "document_id": document_id,
        "document_name": document_name,
        "content": content,
        "page_number": page_number,
        "position": position,
        "client_name": client_name,
        "case_number": case_number,
        "doc_type": doc_type,
        "tags": tags or [],
        "embedding": embedding,
    }
    await client.index(index=CHUNKS_INDEX, id=str(chunk_id), body=body)


async def fetch_chunks_by_document_ids(
    document_ids: list[int],
    per_document: int = 4,
) -> list[dict]:
    """Fetch the first N chunks (ordered by position) for each document_id.

    Used to boost attached documents into the RAG context regardless of whether
    they showed up in the hybrid search top-k. Returns the same shape as
    `hybrid_search` results, with a synthetic `score` of 1.0 so they are kept
    by the relevance threshold filter.
    """
    if not document_ids:
        return []

    client = get_client()
    body = {
        "size": per_document * len(document_ids),
        "query": {"terms": {"document_id": document_ids}},
        "sort": [{"document_id": "asc"}, {"position": "asc"}],
    }

    try:
        result = await client.search(index=CHUNKS_INDEX, body=body)
    except Exception:
        return []

    hits = result.get("hits", {}).get("hits", [])

    # Limit to N per document, preserving order
    per_doc_count: dict[int, int] = {}
    out: list[dict] = []
    for hit in hits:
        src = hit["_source"]
        doc_id = src["document_id"]
        if per_doc_count.get(doc_id, 0) >= per_document:
            continue
        per_doc_count[doc_id] = per_doc_count.get(doc_id, 0) + 1
        out.append(
            {
                "document_id": doc_id,
                "document_name": src["document_name"],
                "chunk_content": src["content"],
                "page_number": src.get("page_number"),
                "score": 1.0,  # synthetic — bypasses RELEVANCE_THRESHOLD
                "metadata": {
                    "client_name": src.get("client_name"),
                    "case_number": src.get("case_number"),
                    "doc_type": src.get("doc_type"),
                    "tags": src.get("tags", []),
                },
                "_attached": True,
            }
        )
    return out


async def hybrid_search(
    query: str,
    filters: dict | None = None,
    top_k: int = 10,
    user_id: int | None = None,
    query_embedding: list[float] | None = None,
):
    """Hybrid search combining BM25 text search and kNN vector search."""
    client = get_client()

    # Build filter clauses
    filter_clauses = []
    if filters:
        if filters.get("client_name"):
            filter_clauses.append({"term": {"client_name": filters["client_name"]}})
        if filters.get("case_number"):
            filter_clauses.append({"term": {"case_number": filters["case_number"]}})
        if filters.get("doc_type"):
            filter_clauses.append({"term": {"doc_type": filters["doc_type"]}})
        if filters.get("tags"):
            filter_clauses.append({"terms": {"tags": filters["tags"]}})

    # BM25 text search
    text_query = {
        "bool": {
            "must": [{"match": {"content": {"query": query, "analyzer": "portuguese"}}}],
            "filter": filter_clauses,
        }
    }

    # If we have an embedding, do hybrid search
    if query_embedding:
        body = {
            "size": top_k,
            "query": {
                "hybrid": {
                    "queries": [
                        text_query,
                        {
                            "knn": {
                                "embedding": {
                                    "vector": query_embedding,
                                    "k": top_k,
                                }
                            }
                        },
                    ]
                }
            },
        }
    else:
        body = {"size": top_k, "query": text_query}

    search_params = {}
    if query_embedding:
        search_params["search_pipeline"] = HYBRID_SEARCH_PIPELINE

    try:
        result = await client.search(index=CHUNKS_INDEX, body=body, params=search_params)
    except Exception:
        # Fallback to simple BM25 text search if hybrid fails
        fallback_body = {"size": top_k, "query": text_query}
        result = await client.search(index=CHUNKS_INDEX, body=fallback_body)

    hits = result.get("hits", {}).get("hits", [])

    return {
        "results": [
            {
                "document_id": hit["_source"]["document_id"],
                "document_name": hit["_source"]["document_name"],
                "chunk_content": hit["_source"]["content"],
                "page_number": hit["_source"].get("page_number"),
                "score": hit["_score"],
                "metadata": {
                    "client_name": hit["_source"].get("client_name"),
                    "case_number": hit["_source"].get("case_number"),
                    "doc_type": hit["_source"].get("doc_type"),
                    "tags": hit["_source"].get("tags", []),
                },
            }
            for hit in hits
        ],
        "total": result.get("hits", {}).get("total", {}).get("value", 0),
        "query": query,
    }
