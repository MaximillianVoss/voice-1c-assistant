from __future__ import annotations

import unittest
from pathlib import Path

import numpy as np

from app.core.config import Settings
from app.db.repository import RepositorySearchResult
from app.services.answer_service import AnswerService
from app.services.asr_service import ASRService
from app.services.embedding_service import EmbeddingService
from app.services.ingestion_service import IngestionService
from app.services.retrieval_service import RetrievalService

BASE_DIR = Path(__file__).resolve().parents[1]


class FakeRepository:
    def __init__(self) -> None:
        self.documents: list[dict] = []

    def replace_all_documents(self, documents: list[dict]) -> None:
        self.documents = documents

    def search_chunks(self, embedding: list[float], limit: int) -> list[RepositorySearchResult]:
        query_vector = np.array(embedding, dtype=np.float32)
        matches: list[RepositorySearchResult] = []

        for document in self.documents:
            for chunk in document["chunks"]:
                chunk_vector = np.array(chunk["embedding"], dtype=np.float32)
                similarity = float(np.dot(query_vector, chunk_vector))
                distance = max(0.0, 1.0 - similarity)
                matches.append(
                    RepositorySearchResult(
                        title=document["title"],
                        source_path=document["source_path"],
                        chunk_index=chunk["chunk_index"],
                        content=chunk["content"],
                        distance=distance,
                    )
                )

        matches.sort(key=lambda item: item.distance)
        return matches[:limit]


class PipelineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = Settings(
            _env_file=None,
            embedding_provider="hash",
            asr_provider="mock",
            models_local_only=True,
            knowledge_base_dir=BASE_DIR / "data" / "knowledge_base",
        )
        self.repository = FakeRepository()
        self.embedding_service = EmbeddingService(self.settings)
        self.ingestion_service = IngestionService(
            repository=self.repository,
            embedding_service=self.embedding_service,
            settings=self.settings,
        )
        self.answer_service = AnswerService(self.settings)
        self.retrieval_service = RetrievalService(self.repository, self.embedding_service)

    def test_ingestion_indexes_demo_documents(self) -> None:
        summary = self.ingestion_service.ingest_directory()

        self.assertEqual(summary.documents_count, 4)
        self.assertGreater(summary.chunks_count, 3)
        self.assertEqual(summary.embedding_provider, "hash")

    def test_retrieval_returns_shift_close_document(self) -> None:
        self.ingestion_service.ingest_directory()

        matches = self.retrieval_service.search("Как закрыть смену кассира?", limit=3)
        answer, confidence = self.answer_service.build_answer("Как закрыть смену кассира?", matches)

        self.assertTrue(matches)
        self.assertEqual(matches[0].title, "Закрытие смены кассира")
        self.assertIn("закрыть розничную смену", answer.lower())
        self.assertGreater(confidence, 0.2)

    def test_mock_asr_uses_transcript_override(self) -> None:
        service = ASRService(self.settings)

        result = service.transcribe(Path("dummy.webm"), fallback_text="Как оформить возврат покупателя?")

        self.assertEqual(result.provider, "mock")
        self.assertEqual(result.text, "Как оформить возврат покупателя?")


if __name__ == "__main__":
    unittest.main()
