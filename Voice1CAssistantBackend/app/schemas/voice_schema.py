from __future__ import annotations

from app.schemas.ask_schema import AskResponse


class VoiceAskResponse(AskResponse):
    transcript: str
    transcription_provider: str
