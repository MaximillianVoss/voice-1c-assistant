from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass
from typing import Sequence

import numpy as np

from app.core.config import Settings, get_settings
from app.utils.text_utils import keyword_tokens

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class EmbeddingInfo:
    requested_provider: str
    active_provider: str
    dimension: int


class EmbeddingService:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._model = None
        self._active_provider = "hash" if self.settings.embedding_provider == "hash" else "initializing"

    @property
    def info(self) -> EmbeddingInfo:
        return EmbeddingInfo(
            requested_provider=self.settings.embedding_provider,
            active_provider=self._active_provider,
            dimension=self.settings.embedding_dimension,
        )

    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []
        model = self._get_sentence_transformer()
        if model is None:
            return [self._hash_embedding(text) for text in texts]

        vectors = model.encode(
            list(texts),
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        self._active_provider = "sentence_transformers"
        return [vector.astype(np.float32).tolist() for vector in vectors]

    def _get_sentence_transformer(self):
        if self.settings.embedding_provider == "hash":
            return None
        if self._model is not None:
            return self._model

        try:
            from sentence_transformers import SentenceTransformer
        except Exception as exc:
            if self.settings.embedding_provider == "sentence_transformers":
                raise RuntimeError("sentence-transformers is not available.") from exc
            logger.warning("sentence-transformers import failed, using hash embeddings: %s", exc)
            self._active_provider = "hash"
            return None

        try:
            self._model = SentenceTransformer(
                self.settings.embedding_model_name,
                cache_folder=str(self.settings.model_cache_dir),
                local_files_only=self.settings.models_local_only,
            )
        except Exception as exc:
            if self.settings.embedding_provider == "sentence_transformers":
                raise RuntimeError("Failed to initialize sentence-transformers model.") from exc
            logger.warning("SentenceTransformer initialization failed, using hash embeddings: %s", exc)
            self._active_provider = "hash"
            return None

        self._active_provider = "sentence_transformers"
        return self._model

    def _hash_embedding(self, text: str) -> list[float]:
        vector = np.zeros(self.settings.embedding_dimension, dtype=np.float32)
        tokens = keyword_tokens(text) or [text.lower()]

        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            for offset in range(0, len(digest), 4):
                chunk = digest[offset : offset + 4]
                if len(chunk) < 4:
                    continue
                index = int.from_bytes(chunk, byteorder="little", signed=False) % self.settings.embedding_dimension
                sign = 1.0 if chunk[0] % 2 == 0 else -1.0
                vector[index] += sign

        norm = np.linalg.norm(vector)
        if norm > 0:
            vector /= norm
        self._active_provider = "hash"
        return vector.tolist()
