"""Application configuration from environment variables."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # General
    app_name: str = "acervuz.ia"
    app_env: str = "development"
    # "juridico": prompt jurídico + tools de execução penal.
    # "generico": RAG puro sobre o acervo, sem tools de domínio (ex.: cliente RH).
    domain_profile: str = "juridico"
    app_port: int = 8000
    app_secret_key: str = "change-me"
    app_url: str = "http://localhost:8000"
    frontend_url: str = "http://localhost:3000"

    # Database
    database_url: str = "sqlite+aiosqlite:///./data/acervus.db"

    # OpenSearch
    opensearch_host: str = "localhost"
    opensearch_port: int = 9200
    opensearch_user: str = "admin"
    opensearch_password: str = "admin"
    opensearch_index_prefix: str = "acervus"

    # LLM
    llm_mode: str = "local"  # "local" or "cloud"
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llama3"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"

    # Embeddings
    embedding_mode: str = "local"
    embedding_model: str = "intfloat/multilingual-e5-large"

    # Document Processing
    upload_dir: str = "./data/uploads"
    watch_dir: str = "./data/watch"
    max_file_size_mb: int = 100
    chunk_size: int = 512
    chunk_overlap: int = 64

    # OCR
    ocr_enabled: bool = True
    ocr_language: str = "por"

    # Auth
    jwt_secret: str = "change-me"
    jwt_expiration_hours: int = 24
    admin_email: str = "admin@acervus.local"
    admin_password: str = "change-me"

    # Telegram
    telegram_bot_token: str | None = None

    # PII
    pii_redaction_enabled: bool = False

    # Observability
    log_level: str = "INFO"
    log_format: str = "json"

    # Performance
    workers: int = 2
    cache_ttl_seconds: int = 300
    max_concurrent_indexing: int = 2

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


settings = Settings()
