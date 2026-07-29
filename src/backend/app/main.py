"""acervuz.ia - API Backend"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routes import auth, chat, documents, search, admin, health

logger = logging.getLogger(__name__)

_INSECURE_DEFAULTS = {"change-me"}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    # Security check: reject insecure secrets in production
    insecure_secrets = []
    if settings.jwt_secret in _INSECURE_DEFAULTS:
        insecure_secrets.append("JWT_SECRET")
    if settings.app_secret_key in _INSECURE_DEFAULTS:
        insecure_secrets.append("APP_SECRET_KEY")

    if insecure_secrets:
        if settings.app_env != "development":
            raise RuntimeError(
                f"Recusando iniciar: segredos inseguros detectados ({', '.join(insecure_secrets)}). "
                "Defina valores seguros nas variáveis de ambiente antes de rodar em produção."
            )
        else:
            logger.warning(
                "ATENÇÃO: Segredos com valor padrão detectados (%s). "
                "Aceitável apenas em desenvolvimento.",
                ", ".join(insecure_secrets),
            )

    # Startup: initialize services
    from app.services.opensearch import ensure_indexes
    from app.services.database import init_db

    await init_db()
    await ensure_indexes()
    yield
    # Shutdown: cleanup
    from app.services.opensearch import close_client
    await close_client()


app = FastAPI(
    title="acervuz.ia API",
    description="Inteligência que lê o seu acervo.",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — CSRF is mitigated by JWT in Authorization header (not cookie-based sessions).
# Origins are restricted to the configured frontend URL; methods are explicit.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Routes
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(documents.router, prefix="/api/documents", tags=["Documents"])
app.include_router(search.router, prefix="/api/search", tags=["Search"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])
