from __future__ import annotations

from pydantic import BaseModel, Field

from app.schemas.ask_schema import SourceMatch


class SearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=2000)
    limit: int = Field(default=4, ge=1, le=8)


class SearchResponse(BaseModel):
    query: str
    embedding_provider: str
    matches: list[SourceMatch] = Field(default_factory=list)
