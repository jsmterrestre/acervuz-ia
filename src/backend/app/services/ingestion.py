"""Document ingestion pipeline."""

import asyncio
from datetime import datetime, timezone
from pathlib import Path

import structlog

from app.config import settings

logger = structlog.get_logger()

# Simple in-process queue for MVP
_processing_queue: asyncio.Queue = asyncio.Queue()


async def queue_document_processing(document_id: int):
    """Add document to processing queue."""
    await _processing_queue.put(document_id)
    # Start processing in background
    asyncio.create_task(_process_document(document_id))


async def _process_document(document_id: int):
    """Full ingestion pipeline for a single document."""
    from app.services.database import async_session
    from app.models.database import Document, Chunk
    from app.services.embeddings import get_document_embedding
    from app.services.opensearch import index_chunk
    from sqlalchemy import select

    async with async_session() as session:
        result = await session.execute(
            select(Document).where(Document.id == document_id)
        )
        doc = result.scalar_one_or_none()
        if not doc:
            return

        try:
            # Update status
            doc.status = "processing"
            await session.commit()

            logger.info("processing_document", document_id=doc.id, filename=doc.filename)

            # 1. Extract text
            text, pages = await _extract_text(doc.file_path, doc.mime_type)

            if not text.strip():
                # Try OCR fallback
                if settings.ocr_enabled:
                    text, pages = await _ocr_extract(doc.file_path)

            if not text.strip():
                doc.status = "error"
                doc.error_message = "Não foi possível extrair texto do documento"
                await session.commit()
                return

            # 2. Chunk text
            chunks = _chunk_text(text, pages)

            # 3. Generate embeddings and index
            chunk_count = 0
            for i, chunk_data in enumerate(chunks):
                embedding = await get_document_embedding(chunk_data["content"])

                # Save to database
                db_chunk = Chunk(
                    document_id=doc.id,
                    content=chunk_data["content"],
                    page_number=chunk_data.get("page_number"),
                    position=i,
                    token_count=len(chunk_data["content"].split()),
                )
                session.add(db_chunk)
                await session.flush()

                # Index in OpenSearch
                await index_chunk(
                    chunk_id=db_chunk.id,
                    document_id=doc.id,
                    document_name=doc.filename,
                    content=chunk_data["content"],
                    embedding=embedding,
                    page_number=chunk_data.get("page_number"),
                    position=i,
                    client_name=doc.client_name,
                    case_number=doc.case_number,
                    doc_type=doc.doc_type,
                    tags=doc.tags,
                )
                chunk_count += 1

            doc.status = "indexed"
            doc.chunk_count = chunk_count
            doc.indexed_at = datetime.now(timezone.utc)
            await session.commit()

            logger.info(
                "document_indexed",
                document_id=doc.id,
                chunks=chunk_count,
            )

        except Exception as e:
            doc.status = "error"
            doc.error_message = str(e)
            await session.commit()
            logger.error("ingestion_error", document_id=doc.id, error=str(e))


async def _extract_text(file_path: str, mime_type: str | None) -> tuple[str, dict]:
    """Extract text from document. Returns (text, {page_num: text})."""
    path = Path(file_path)
    ext = path.suffix.lower()
    pages = {}

    if ext == ".txt":
        text = path.read_text(encoding="utf-8", errors="ignore")
        pages[1] = text
        return text, pages

    elif ext == ".pdf":
        from PyPDF2 import PdfReader

        reader = PdfReader(str(path))
        all_text = []
        for i, page in enumerate(reader.pages, 1):
            page_text = page.extract_text() or ""
            pages[i] = page_text
            all_text.append(page_text)
        return "\n\n".join(all_text), pages

    elif ext == ".docx":
        from docx import Document as DocxDocument

        doc = DocxDocument(str(path))
        text = "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())
        pages[1] = text
        return text, pages

    elif ext in (".html", ".htm"):
        from bs4 import BeautifulSoup

        html = path.read_text(encoding="utf-8", errors="ignore")
        soup = BeautifulSoup(html, "html.parser")
        text = soup.get_text(separator="\n", strip=True)
        pages[1] = text
        return text, pages

    return "", pages


async def _ocr_extract(file_path: str) -> tuple[str, dict]:
    """OCR fallback for scanned documents.

    Processes pages one at a time to avoid loading all pages as PIL images
    simultaneously, which could cause OOM on large scanned PDFs.
    """
    try:
        from pdf2image import convert_from_path, pdfinfo_from_path
        import pytesseract

        info = pdfinfo_from_path(file_path)
        total_pages = info.get("Pages", 0)

        pages = {}
        all_text = []
        for page_num in range(1, total_pages + 1):
            images = convert_from_path(
                file_path, first_page=page_num, last_page=page_num
            )
            if images:
                text = pytesseract.image_to_string(
                    images[0], lang=settings.ocr_language
                )
                pages[page_num] = text
                all_text.append(text)
                del images  # free memory immediately
        return "\n\n".join(all_text), pages
    except Exception:
        return "", {}


def _chunk_text(
    text: str, pages: dict, chunk_size: int | None = None, overlap: int | None = None
) -> list[dict]:
    """Split text into overlapping chunks with page tracking.

    NOTE: chunk_size is measured in **words**, not tokens. For Portuguese legal
    text, the token count will typically be 20-40% higher than the word count.
    The CHUNK_SIZE setting in config.py is in words (default 512 words).
    """
    chunk_size = chunk_size or settings.chunk_size
    overlap = overlap or settings.chunk_overlap

    words = text.split()
    chunks = []
    i = 0

    while i < len(words):
        chunk_words = words[i : i + chunk_size]
        chunk_content = " ".join(chunk_words)

        # Determine page number (approximate)
        char_pos = len(" ".join(words[:i]))
        page_number = _find_page_number(char_pos, text, pages)

        chunks.append({
            "content": chunk_content,
            "page_number": page_number,
        })
        i += chunk_size - overlap

    return chunks


def _find_page_number(char_pos: int, full_text: str, pages: dict) -> int | None:
    """Approximate which page a character position belongs to."""
    if not pages:
        return None
    cumulative = 0
    for page_num in sorted(pages.keys()):
        cumulative += len(pages[page_num])
        if char_pos <= cumulative:
            return page_num
    return max(pages.keys()) if pages else None
