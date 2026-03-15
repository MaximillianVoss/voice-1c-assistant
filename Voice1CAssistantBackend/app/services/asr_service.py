from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

from app.core.config import Settings, get_settings

logger = logging.getLogger(__name__)


class ASRUnavailableError(RuntimeError):
    pass


@dataclass(slots=True)
class TranscriptionResult:
    text: str
    provider: str


class ASRService:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._model = None
        self._active_provider = "mock" if self.settings.asr_provider == "mock" else "initializing"

    @property
    def active_provider(self) -> str:
        return self._active_provider

    def transcribe(self, audio_path: Path, fallback_text: str | None = None) -> TranscriptionResult:
        model = self._get_model()
        if model is None:
            if fallback_text:
                self._active_provider = "mock"
                return TranscriptionResult(text=fallback_text.strip(), provider="mock")
            raise ASRUnavailableError(
                "ASR model is unavailable. Set ASR_PROVIDER=mock for emulation or provide transcript_override."
            )

        try:
            segments, _info = model.transcribe(
                str(audio_path),
                language=self.settings.asr_language,
                beam_size=1,
                vad_filter=True,
            )
            text = " ".join(segment.text.strip() for segment in segments).strip()
        except Exception as exc:
            if fallback_text:
                logger.warning("Transcription failed, using mock transcript: %s", exc)
                self._active_provider = "mock"
                return TranscriptionResult(text=fallback_text.strip(), provider="mock")
            raise ASRUnavailableError("faster-whisper failed to transcribe the audio file.") from exc

        if not text:
            if fallback_text:
                self._active_provider = "mock"
                return TranscriptionResult(text=fallback_text.strip(), provider="mock")
            raise ASRUnavailableError("Speech was not detected in the audio file.")

        self._active_provider = "faster_whisper"
        return TranscriptionResult(text=text, provider="faster_whisper")

    def _get_model(self):
        if self.settings.asr_provider == "mock":
            self._active_provider = "mock"
            return None
        if self._model is not None:
            return self._model

        try:
            from faster_whisper import WhisperModel
        except Exception as exc:
            if self.settings.asr_provider == "faster_whisper":
                raise ASRUnavailableError("faster-whisper is not installed.") from exc
            logger.warning("faster-whisper import failed, using mock ASR: %s", exc)
            self._active_provider = "mock"
            return None

        try:
            self._model = WhisperModel(
                self.settings.asr_model_size,
                device=self.settings.asr_device,
                compute_type=self.settings.asr_compute_type,
                download_root=str(self.settings.model_cache_dir),
                local_files_only=self.settings.models_local_only,
            )
        except Exception as exc:
            if self.settings.asr_provider == "faster_whisper":
                raise ASRUnavailableError("Failed to initialize faster-whisper model.") from exc
            logger.warning("Whisper model initialization failed, using mock ASR: %s", exc)
            self._active_provider = "mock"
            return None

        self._active_provider = "faster_whisper"
        return self._model
