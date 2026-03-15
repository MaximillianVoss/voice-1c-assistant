from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.config import get_settings
from app.schemas.ask_schema import AskRequest, AskResponse, SourceMatch
from app.services import get_answer_service, get_retrieval_service
from app.services.answer_service import AnswerService
from app.services.retrieval_service import RetrievalService

settings = get_settings()
router = APIRouter(prefix=f"{settings.api_prefix}/ask", tags=["ask"])


@router.post("", response_model=AskResponse)
def ask_question(
    payload: AskRequest,
    retrieval_service: RetrievalService = Depends(get_retrieval_service),
    answer_service: AnswerService = Depends(get_answer_service),
) -> AskResponse:
    matches = retrieval_service.search(payload.question, payload.limit)
    answer, confidence = answer_service.build_answer(payload.question, matches)
    return AskResponse(
        question=payload.question,
        answer=answer,
        confidence=confidence,
        embedding_provider=retrieval_service.active_embedding_provider,
        sources=[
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
