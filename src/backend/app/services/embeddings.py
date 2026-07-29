"""Embedding service - local or cloud embeddings.

NOTE: multilingual-e5-large uses ~2.2GB RAM per process. When using local
embeddings, run with a single worker (WORKERS=1) to avoid OOM. The model is
loaded once per worker process via the _local_model singleton below.
"""

from app.config import settings

_local_model = None


def _get_local_model():
    global _local_model
    if _local_model is None:
        from sentence_transformers import SentenceTransformer
        _local_model = SentenceTransformer(settings.embedding_model)
    return _local_model


async def get_query_embedding(text: str) -> list[float]:
    """Get embedding vector for a query."""
    if settings.embedding_mode == "local":
        model = _get_local_model()
        # e5 models require "query: " prefix for queries
        embedding = model.encode(f"query: {text}", normalize_embeddings=True)
        return embedding.tolist()
    else:
        return await _openai_embedding(text)


async def get_document_embedding(text: str) -> list[float]:
    """Get embedding vector for a document chunk."""
    if settings.embedding_mode == "local":
        model = _get_local_model()
        # e5 models require "passage: " prefix for documents
        embedding = model.encode(f"passage: {text}", normalize_embeddings=True)
        return embedding.tolist()
    else:
        return await _openai_embedding(text)


async def _openai_embedding(text: str) -> list[float]:
    from openai import AsyncOpenAI

    client = AsyncOpenAI(api_key=settings.openai_api_key)
    model = (
        settings.openai_embedding_model
        if hasattr(settings, "openai_embedding_model")
        else "text-embedding-3-small"
    )
    # Trunca pra 1024 dims pra casar com o mapping knn_vector do OpenSearch
    # (que foi dimensionado pro multilingual-e5-large local, tambem 1024).
    response = await client.embeddings.create(
        model=model,
        input=text,
        dimensions=1024,
    )
    return response.data[0].embedding
