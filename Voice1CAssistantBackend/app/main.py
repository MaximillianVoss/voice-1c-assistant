from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes_ask import router as ask_router
from app.api.routes_health import router as health_router
from app.api.routes_search import router as search_router
from app.api.routes_voice import router as voice_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.repository import KnowledgeRepository, get_memory_repository
from app.db.session import SessionLocal, init_db
from app.services import get_embedding_service, resolve_storage_provider
from app.services.ingestion_service import IngestionSummary, IngestionService
from app.web.routes import router as web_router

logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    configure_logging(settings.debug)
    settings.ensure_directories()
    storage_provider = resolve_storage_provider()

    if storage_provider == "postgres":
        init_db()
        with SessionLocal() as session:
            repository = KnowledgeRepository(session)
            if settings.auto_ingest_on_startup and repository.count_chunks() == 0:
                summary: IngestionSummary = IngestionService(
                    repository=repository,
                    embedding_service=get_embedding_service(),
                    settings=settings,
                ).ingest_directory()
                logger.info(
                    "Knowledge base indexed: %s documents, %s chunks, provider=%s storage=%s",
                    summary.documents_count,
                    summary.chunks_count,
                    summary.embedding_provider,
                    storage_provider,
                )
    else:
        repository = get_memory_repository()
        if settings.auto_ingest_on_startup and repository.count_chunks() == 0:
            summary = IngestionService(
                repository=repository,
                embedding_service=get_embedding_service(),
                settings=settings,
            ).ingest_directory()
            logger.warning(
                "PostgreSQL is unavailable, using in-memory storage. Indexed %s documents and %s chunks.",
                summary.documents_count,
                summary.chunks_count,
            )
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(ask_router)
app.include_router(search_router)
app.include_router(voice_router)
app.include_router(web_router)

app.mount("/static", StaticFiles(directory="app/web/static"), name="static")
