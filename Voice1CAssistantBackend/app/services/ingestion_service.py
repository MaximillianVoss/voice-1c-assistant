from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from app.core.config import Settings, get_settings
from app.db.repository import KnowledgeRepository
from app.services.embedding_service import EmbeddingService
from app.utils.text_utils import chunk_text, extract_title, markdown_to_text


@dataclass(slots=True)
class IngestionSummary:
    documents_count: int
    chunks_count: int
    embedding_provider: str


class IngestionService:
    SUPPORTED_EXTENSIONS = {".md", ".txt"}

    def __init__(
        self,
        repository: KnowledgeRepository,
        embedding_service: EmbeddingService,
        settings: Settings | None = None,
    ) -> None:
        self.repository = repository
        self.embedding_service = embedding_service
        self.settings = settings or get_settings()

    def ingest_directory(self, directory: Path | None = None) -> IngestionSummary:
        directory = directory or self.settings.knowledge_base_dir
        documents_payload: list[dict] = []
        total_chunks = 0

        for path in sorted(directory.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
                continue

            raw_text = path.read_text(encoding="utf-8")
            normalized_text = markdown_to_text(raw_text)
            chunks = chunk_text(
                normalized_text,
                chunk_size=self.settings.chunk_size,
                overlap=self.settings.chunk_overlap,
            )
            if not chunks:
                continue

            embeddings = self.embedding_service.embed_texts(chunks)
            total_chunks += len(chunks)
            documents_payload.append(
                {
                    "external_id": path.relative_to(directory).as_posix(),
                    "title": extract_title(raw_text, path),
                    "source_path": str(path.relative_to(self.settings.knowledge_base_dir).as_posix()),
                    "metadata_json": {"filename": path.name},
                    "chunks": [
                        {
                            "chunk_index": index,
                            "content": chunk,
                            "embedding": embedding,
                        }
                        for index, (chunk, embedding) in enumerate(zip(chunks, embeddings, strict=True))
                    ],
                }
            )

        self.repository.replace_all_documents(documents_payload)
        return IngestionSummary(
            documents_count=len(documents_payload),
            chunks_count=total_chunks,
            embedding_provider=self.embedding_service.info.active_provider,
        )
