"""Monitoring service - system status and health checks."""

import structlog
from sqlalchemy import select, func

from app.config import settings

logger = structlog.get_logger()


async def get_system_status() -> dict:
    """Get comprehensive system status.

    Each section is wrapped in try/except so a single failing component
    does not crash the entire status endpoint.
    """
    errors: list[str] = []

    # Database stats
    total = 0
    indexed = 0
    pending = 0
    last_indexed = None
    try:
        from app.services.database import async_session
        from app.models.database import Document

        async with async_session() as session:
            total = (await session.execute(select(func.count(Document.id)))).scalar() or 0
            indexed = (
                await session.execute(
                    select(func.count(Document.id)).where(Document.status == "indexed")
                )
            ).scalar() or 0
            pending = (
                await session.execute(
                    select(func.count(Document.id)).where(
                        Document.status.in_(["pending", "processing"])
                    )
                )
            ).scalar() or 0
            last_indexed = (
                await session.execute(
                    select(func.max(Document.indexed_at))
                )
            ).scalar()
    except Exception as e:
        logger.error("monitoring_db_error", error=str(e))
        errors.append("database")

    # OpenSearch check
    opensearch_ok = False
    try:
        from app.services.opensearch import get_client
        client = get_client()
        info = await client.info()
        opensearch_ok = True
    except Exception as e:
        logger.error("monitoring_opensearch_error", error=str(e))
        errors.append("opensearch")

    # LLM check
    llm_ok = False
    try:
        if settings.llm_mode == "local":
            import httpx
            async with httpx.AsyncClient(timeout=5.0) as client:
                r = await client.get(f"{settings.ollama_host}/api/tags")
                llm_ok = r.status_code == 200
        else:
            llm_ok = bool(settings.openai_api_key)
    except Exception as e:
        logger.error("monitoring_llm_error", error=str(e))
        errors.append("llm")

    # Storage
    storage_used = 0.0
    try:
        from pathlib import Path

        upload_path = Path(settings.upload_dir)
        if upload_path.exists():
            storage_used = sum(
                f.stat().st_size for f in upload_path.rglob("*") if f.is_file()
            ) / (1024 * 1024)
    except Exception as e:
        logger.error("monitoring_storage_error", error=str(e))
        errors.append("storage")

    overall = "healthy"
    if errors:
        overall = "error"
    elif not opensearch_ok or not llm_ok:
        overall = "degraded"

    result = {
        "status": overall,
        "opensearch_connected": opensearch_ok,
        "llm_available": llm_ok,
        "total_documents": total,
        "indexed_documents": indexed,
        "pending_documents": pending,
        "storage_used_mb": round(storage_used, 2),
        "last_indexing_at": last_indexed,
    }
    if errors:
        result["errors"] = errors

    return result
