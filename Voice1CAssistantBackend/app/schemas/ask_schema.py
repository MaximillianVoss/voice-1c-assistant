from __future__ import annotations

from pydantic import BaseModel, Field


class SourceMatch(BaseModel):
    title: str
    source_path: str
    snippet: str
    score: float = Field(ge=0.0, le=1.0)
    chunk_index: int = Field(ge=0)


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    limit: int = Field(default=4, ge=1, le=8)


class AskResponse(BaseModel):
    question: str
    answer: str
    confidence: float = Field(ge=0.0, le=1.0)
    embedding_provider: str
    sources: list[SourceMatch] = Field(default_factory=list)
