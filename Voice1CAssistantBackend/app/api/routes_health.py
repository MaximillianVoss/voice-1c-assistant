from fastapi import APIRouter
from fastapi import Depends

from app.services import get_asr_service, get_embedding_service, get_repository, resolve_storage_provider
from app.services.asr_service import ASRService
from app.services.embedding_service import EmbeddingService

router = APIRouter()

@router.get("/health")
def health(
    repository=Depends(get_repository),
    embedding_service: EmbeddingService = Depends(get_embedding_service),
    asr_service: ASRService = Depends(get_asr_service),
):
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
        "storage_provider": resolve_storage_provider(),
        "embedding_provider": embedding_service.info.active_provider,
        "asr_provider": asr_service.active_provider,
    }
    if details:
        payload["details"] = details
    return payload
