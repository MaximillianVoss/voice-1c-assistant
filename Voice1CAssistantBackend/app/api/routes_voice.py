from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.core.config import get_settings
from app.schemas.ask_schema import SourceMatch
from app.schemas.voice_schema import VoiceAskResponse
from app.services import get_answer_service, get_asr_service, get_retrieval_service
from app.services.answer_service import AnswerService
from app.services.asr_service import ASRService, ASRUnavailableError
from app.services.retrieval_service import RetrievalService
from app.utils.audio_utils import remove_file_safely, save_upload_to_disk

settings = get_settings()
router = APIRouter(prefix=f"{settings.api_prefix}/voice", tags=["voice"])


@router.post("/ask", response_model=VoiceAskResponse)
async def ask_by_voice(
    audio: UploadFile = File(...),
    limit: int = Form(default=settings.retrieval_limit),
    transcript_override: str | None = Form(default=None),
    asr_service: ASRService = Depends(get_asr_service),
    retrieval_service: RetrievalService = Depends(get_retrieval_service),
    answer_service: AnswerService = Depends(get_answer_service),
) -> VoiceAskResponse:
    temp_path = None
    try:
        temp_path = await save_upload_to_disk(audio, settings.upload_dir)
        transcription = asr_service.transcribe(temp_path, fallback_text=transcript_override)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ASRUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    finally:
        remove_file_safely(temp_path)

    matches = retrieval_service.search(transcription.text, limit)
    answer, confidence = answer_service.build_answer(transcription.text, matches)
    return VoiceAskResponse(
        question=transcription.text,
        transcript=transcription.text,
        transcription_provider=transcription.provider,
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
