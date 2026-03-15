from __future__ import annotations

from functools import lru_cache

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.repository import KnowledgeRepository
from app.db.session import get_db
from app.services.answer_service import AnswerService
from app.services.asr_service import ASRService
from app.services.embedding_service import EmbeddingService
from app.services.ingestion_service import IngestionService
from app.services.retrieval_service import RetrievalService


@lru_cache
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService(get_settings())


@lru_cache
def get_answer_service() -> AnswerService:
    return AnswerService(get_settings())


@lru_cache
def get_asr_service() -> ASRService:
    return ASRService(get_settings())


def get_repository(db: Session = Depends(get_db)) -> KnowledgeRepository:
    return KnowledgeRepository(db)


def get_retrieval_service(
    repository: KnowledgeRepository = Depends(get_repository),
    embedding_service: EmbeddingService = Depends(get_embedding_service),
) -> RetrievalService:
    return RetrievalService(repository=repository, embedding_service=embedding_service)


def get_ingestion_service(
    repository: KnowledgeRepository = Depends(get_repository),
    embedding_service: EmbeddingService = Depends(get_embedding_service),
) -> IngestionService:
    return IngestionService(repository=repository, embedding_service=embedding_service, settings=get_settings())
