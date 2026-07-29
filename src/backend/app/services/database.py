"""Database service - SQLAlchemy async operations.

TODO: Each function currently creates its own async session. For proper atomicity
across multiple operations in a single request, migrate to request-scoped sessions
via FastAPI dependency injection (e.g. `async def get_db() -> AsyncGenerator`).
Acceptable for MVP but should be addressed before production.
"""

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select, func

from app.config import settings
from app.models.database import (
    Base, User, Document, Conversation, Message, AuditLog,
)

engine = create_async_engine(settings.database_url, echo=settings.app_env == "development")
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db():
    """Create tables, run lightweight migrations, and seed admin user."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        # Lightweight migrations (add columns without Alembic).
        # Cada entrada: (tabela, coluna, definição SQL).
        from sqlalchemy import text
        migrations = [
            ("messages", "tool_results", "JSON"),
        ]
        for table, column, col_type in migrations:
            cols_result = await conn.execute(text(f"PRAGMA table_info({table})"))
            existing = {row[1] for row in cols_result.fetchall()}
            if column not in existing:
                await conn.execute(
                    text(f"ALTER TABLE {table} ADD COLUMN {column} {col_type}")
                )

    # Seed admin user if not exists
    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.email == settings.admin_email)
        )
        if not result.scalar_one_or_none():
            from passlib.context import CryptContext
            pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
            admin = User(
                name="Administrador",
                email=settings.admin_email,
                password_hash=pwd.hash(settings.admin_password),
                role="admin",
            )
            session.add(admin)
            await session.commit()


async def get_user_by_email(email: str) -> User | None:
    async with async_session() as session:
        result = await session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()


async def get_user_by_id(user_id: int) -> User | None:
    async with async_session() as session:
        result = await session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()


async def create_user(name: str, email: str, password_hash: str, role: str) -> User:
    async with async_session() as session:
        user = User(name=name, email=email, password_hash=password_hash, role=role)
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user


async def get_document_by_hash(file_hash: str) -> Document | None:
    async with async_session() as session:
        result = await session.execute(
            select(Document).where(Document.file_hash == file_hash)
        )
        return result.scalar_one_or_none()


async def create_document(
    filename: str, file_path: str, file_hash: str, size: int,
    mime_type: str | None, uploaded_by: int, client_name: str | None = None,
    case_number: str | None = None, doc_type: str | None = None,
    tags: list[str] | None = None,
) -> Document:
    async with async_session() as session:
        doc = Document(
            filename=filename, file_path=file_path, file_hash=file_hash,
            size=size, mime_type=mime_type, uploaded_by=uploaded_by,
            client_name=client_name, case_number=case_number,
            doc_type=doc_type, tags=tags or [],
        )
        session.add(doc)
        await session.commit()
        await session.refresh(doc)
        return doc


async def get_document_by_id(
    document_id: int, user_id: int | None = None, user_role: str | None = None,
) -> Document | None:
    """Fetch a document by ID with optional ownership check.

    Admins bypass the ownership filter. Non-admin users only see their own documents.
    """
    async with async_session() as session:
        query = select(Document).where(Document.id == document_id)
        if user_id is not None and user_role != "admin":
            query = query.where(Document.uploaded_by == user_id)
        result = await session.execute(query)
        return result.scalar_one_or_none()


async def list_documents(
    page: int, per_page: int, user_id: int,
    user_role: str = "lawyer",
    client_name: str | None = None, case_number: str | None = None,
    doc_type: str | None = None, status: str | None = None,
    search_query: str | None = None,
):
    async with async_session() as session:
        query = select(Document)
        count_query = select(func.count(Document.id))

        # Non-admin users can only see their own documents
        if user_role != "admin":
            query = query.where(Document.uploaded_by == user_id)
            count_query = count_query.where(Document.uploaded_by == user_id)

        if client_name:
            query = query.where(Document.client_name == client_name)
            count_query = count_query.where(Document.client_name == client_name)
        if case_number:
            query = query.where(Document.case_number == case_number)
            count_query = count_query.where(Document.case_number == case_number)
        if doc_type:
            query = query.where(Document.doc_type == doc_type)
            count_query = count_query.where(Document.doc_type == doc_type)
        if status:
            query = query.where(Document.status == status)
            count_query = count_query.where(Document.status == status)
        if search_query:
            query = query.where(Document.filename.ilike(f"%{search_query}%"))
            count_query = count_query.where(Document.filename.ilike(f"%{search_query}%"))

        total = (await session.execute(count_query)).scalar() or 0
        result = await session.execute(
            query.order_by(Document.created_at.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
        )
        documents = result.scalars().all()

        return {
            "documents": documents,
            "total": total,
            "page": page,
            "per_page": per_page,
        }


async def get_user_conversations(user_id: int):
    async with async_session() as session:
        result = await session.execute(
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
        )
        return result.scalars().all()


async def get_conversation_with_messages(conversation_id: int, user_id: int):
    async with async_session() as session:
        result = await session.execute(
            select(Conversation).where(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id,
            )
        )
        conversation = result.scalar_one_or_none()
        if not conversation:
            return None

        messages_result = await session.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at)
        )
        messages = messages_result.scalars().all()

        return {
            "id": conversation.id,
            "title": conversation.title,
            "messages": messages,
        }


async def update_document_metadata(
    document_id: int, metadata, user_id: int | None = None, user_role: str | None = None,
):
    async with async_session() as session:
        query = select(Document).where(Document.id == document_id)
        if user_id is not None and user_role != "admin":
            query = query.where(Document.uploaded_by == user_id)
        result = await session.execute(query)
        doc = result.scalar_one_or_none()
        if not doc:
            return None
        if metadata.client_name is not None:
            doc.client_name = metadata.client_name
        if metadata.case_number is not None:
            doc.case_number = metadata.case_number
        if metadata.doc_type is not None:
            doc.doc_type = metadata.doc_type
        if metadata.tags is not None:
            doc.tags = metadata.tags
        await session.commit()
        await session.refresh(doc)
        return doc


async def delete_document(
    document_id: int, user_id: int | None = None, user_role: str | None = None,
) -> bool:
    """Delete a document, its chunks, versions, file on disk, and OpenSearch entries.

    Returns True if the document was found and deleted, False otherwise.
    """
    from pathlib import Path

    async with async_session() as session:
        query = select(Document).where(Document.id == document_id)
        if user_id is not None and user_role != "admin":
            query = query.where(Document.uploaded_by == user_id)
        result = await session.execute(query)
        doc = result.scalar_one_or_none()
        if not doc:
            return False

        file_path = doc.file_path

        # Delete related chunks from DB
        from app.models.database import Chunk, DocumentVersion
        await session.execute(
            select(Chunk).where(Chunk.document_id == document_id).execution_options(synchronize_session="fetch")
        )
        from sqlalchemy import delete as sql_delete
        await session.execute(sql_delete(Chunk).where(Chunk.document_id == document_id))
        await session.execute(sql_delete(DocumentVersion).where(DocumentVersion.document_id == document_id))
        await session.delete(doc)
        await session.commit()

    # Delete file from disk
    try:
        p = Path(file_path)
        if p.exists():
            p.unlink()
    except Exception:
        pass

    # Delete chunks from OpenSearch
    try:
        from app.services.opensearch import get_client, CHUNKS_INDEX
        client = get_client()
        await client.delete_by_query(
            index=CHUNKS_INDEX,
            body={"query": {"term": {"document_id": document_id}}},
        )
    except Exception:
        pass

    return True


async def list_users(page: int, per_page: int):
    async with async_session() as session:
        total = (await session.execute(select(func.count(User.id)))).scalar() or 0
        result = await session.execute(
            select(User).offset((page - 1) * per_page).limit(per_page)
        )
        return {"users": result.scalars().all(), "total": total}


async def log_audit(user_id: int, action: str, details: str | None = None):
    """Write an entry to the audit log (LGPD compliance)."""
    async with async_session() as session:
        log = AuditLog(user_id=user_id, action=action, details=details)
        session.add(log)
        await session.commit()


async def list_audit_logs(
    page: int, per_page: int, user_id: int | None = None, action: str | None = None
):
    async with async_session() as session:
        query = select(AuditLog)
        count_query = select(func.count(AuditLog.id))
        if user_id:
            query = query.where(AuditLog.user_id == user_id)
            count_query = count_query.where(AuditLog.user_id == user_id)
        if action:
            query = query.where(AuditLog.action == action)
            count_query = count_query.where(AuditLog.action == action)

        total = (await session.execute(count_query)).scalar() or 0
        result = await session.execute(
            query.order_by(AuditLog.created_at.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
        )
        return {"logs": result.scalars().all(), "total": total}
