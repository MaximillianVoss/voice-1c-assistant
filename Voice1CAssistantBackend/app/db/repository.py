from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.db.models import KnowledgeChunk, KnowledgeDocument


@dataclass(slots=True)
class RepositorySearchResult:
    title: str
    source_path: str
    chunk_index: int
    content: str
    distance: float


class KnowledgeRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def count_documents(self) -> int:
        return self.session.scalar(select(func.count(KnowledgeDocument.id))) or 0

    def count_chunks(self) -> int:
        return self.session.scalar(select(func.count(KnowledgeChunk.id))) or 0

    def clear_knowledge_base(self) -> None:
        self.session.execute(delete(KnowledgeChunk))
        self.session.execute(delete(KnowledgeDocument))
        self.session.flush()

    def replace_all_documents(self, documents: list[dict[str, Any]]) -> None:
        self.clear_knowledge_base()

        for document_payload in documents:
            document = KnowledgeDocument(
                external_id=document_payload["external_id"],
                title=document_payload["title"],
                source_path=document_payload["source_path"],
                metadata_json=document_payload.get("metadata_json", {}),
            )
            self.session.add(document)
            self.session.flush()

            for chunk_payload in document_payload["chunks"]:
                self.session.add(
                    KnowledgeChunk(
                        document_id=document.id,
                        chunk_index=chunk_payload["chunk_index"],
                        content=chunk_payload["content"],
                        embedding=chunk_payload["embedding"],
                    )
                )

        self.session.commit()

    def search_chunks(self, embedding: list[float], limit: int) -> list[RepositorySearchResult]:
        distance = KnowledgeChunk.embedding.cosine_distance(embedding).label("distance")
        query = (
            select(
                KnowledgeDocument.title,
                KnowledgeDocument.source_path,
                KnowledgeChunk.chunk_index,
                KnowledgeChunk.content,
                distance,
            )
            .join(KnowledgeDocument, KnowledgeDocument.id == KnowledgeChunk.document_id)
            .order_by(distance.asc())
            .limit(limit)
        )

        rows = self.session.execute(query).all()
        return [
            RepositorySearchResult(
                title=row.title,
                source_path=row.source_path,
                chunk_index=row.chunk_index,
                content=row.content,
                distance=float(row.distance),
            )
            for row in rows
        ]
