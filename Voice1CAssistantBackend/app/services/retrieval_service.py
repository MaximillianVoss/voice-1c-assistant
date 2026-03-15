from __future__ import annotations

from dataclasses import dataclass

from app.db.repository import KnowledgeRepository
from app.services.embedding_service import EmbeddingService
from app.utils.text_utils import make_snippet, score_text_relevance


@dataclass(slots=True)
class RetrievedChunk:
    title: str
    source_path: str
    chunk_index: int
    content: str
    snippet: str
    vector_score: float
    keyword_score: float
    final_score: float


class RetrievalService:
    def __init__(self, repository: KnowledgeRepository, embedding_service: EmbeddingService) -> None:
        self.repository = repository
        self.embedding_service = embedding_service

    @property
    def active_embedding_provider(self) -> str:
        return self.embedding_service.info.active_provider

    def search(self, query: str, limit: int) -> list[RetrievedChunk]:
        query_embedding = self.embedding_service.embed_query(query)
        raw_matches = self.repository.search_chunks(query_embedding, limit=max(limit * 3, 12))

        ranked: list[RetrievedChunk] = []
        seen_pairs: set[tuple[str, int]] = set()
        for match in raw_matches:
            pair = (match.title, match.chunk_index)
            if pair in seen_pairs:
                continue
            seen_pairs.add(pair)

            vector_score = max(0.0, 1.0 - match.distance)
            keyword_score = score_text_relevance(query, match.content)
            final_score = min(1.0, vector_score * 0.75 + keyword_score * 0.25)
            ranked.append(
                RetrievedChunk(
                    title=match.title,
                    source_path=match.source_path,
                    chunk_index=match.chunk_index,
                    content=match.content,
                    snippet=make_snippet(match.content, query),
                    vector_score=round(vector_score, 4),
                    keyword_score=round(keyword_score, 4),
                    final_score=round(final_score, 4),
                )
            )

        ranked.sort(key=lambda item: (item.final_score, item.vector_score, item.keyword_score), reverse=True)
        return ranked[:limit]
