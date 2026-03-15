from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.config import get_settings
from app.schemas.ask_schema import SourceMatch
from app.schemas.search_schema import SearchRequest, SearchResponse
from app.services import get_retrieval_service
from app.services.retrieval_service import RetrievalService

settings = get_settings()
router = APIRouter(prefix=f"{settings.api_prefix}/search", tags=["search"])


@router.post("", response_model=SearchResponse)
def search(
    payload: SearchRequest,
    retrieval_service: RetrievalService = Depends(get_retrieval_service),
) -> SearchResponse:
    matches = retrieval_service.search(payload.query, payload.limit)
    return SearchResponse(
        query=payload.query,
        embedding_provider=retrieval_service.active_embedding_provider,
        matches=[
            SourceMatch(
                title=match.title,
                source_path=match.source_path,
                snippet=match.snippet,
                score=match.final_score,
                chunk_index=match.chunk_index,
            )
            for match in matches
        ],
    )
