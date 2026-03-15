from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.core.config import get_settings
from app.db.repository import KnowledgeRepository, get_memory_repository
from app.db.session import SessionLocal
from app.services import get_embedding_service, resolve_storage_provider
from app.services.ingestion_service import IngestionService


def main() -> None:
    parser = argparse.ArgumentParser(description="Index knowledge base documents into PostgreSQL/pgvector.")
    parser.add_argument(
        "--path",
        type=Path,
        default=None,
        help="Optional path to a directory with .md/.txt documents.",
    )
    args = parser.parse_args()

    settings = get_settings()
    storage_provider = resolve_storage_provider()
    if storage_provider == "postgres":
        with SessionLocal() as session:
            service = IngestionService(
                repository=KnowledgeRepository(session),
                embedding_service=get_embedding_service(),
                settings=settings,
            )
            summary = service.ingest_directory(args.path)
    else:
        service = IngestionService(
            repository=get_memory_repository(),
            embedding_service=get_embedding_service(),
            settings=settings,
        )
        summary = service.ingest_directory(args.path)

    print(
        "Indexed "
        f"{summary.documents_count} documents and {summary.chunks_count} chunks "
        f"using {summary.embedding_provider} embeddings "
        f"into {storage_provider} storage."
    )


if __name__ == "__main__":
    main()
