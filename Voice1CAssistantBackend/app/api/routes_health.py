from fastapi import APIRouter
from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.repository import KnowledgeRepository
from app.db.session import get_db
from app.services import get_asr_service, get_embedding_service
from app.services.asr_service import ASRService
from app.services.embedding_service import EmbeddingService

router = APIRouter()

@router.get("/health")
def health(
    db: Session = Depends(get_db),
    embedding_service: EmbeddingService = Depends(get_embedding_service),
    asr_service: ASRService = Depends(get_asr_service),
):
    repository = KnowledgeRepository(db)
    status = "ok"
    details = None

    try:
        documents = repository.count_documents()
        chunks = repository.count_chunks()
    except Exception as exc:
        status = "degraded"
        documents = 0
        chunks = 0
        details = str(exc)

    payload = {
        "status": status,
        "documents": documents,
        "chunks": chunks,
        "embedding_provider": embedding_service.info.active_provider,
        "asr_provider": asr_service.active_provider,
    }
    if details:
        payload["details"] = details
    return payload
