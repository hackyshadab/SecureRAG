"""Lazy, local Sentence Transformers embedding adapter."""
from __future__ import annotations

from typing import Protocol


class Embedder(Protocol):
    def embed_texts(self, texts: list[str]) -> list[list[float]]: ...

    def embed_query(self, text: str) -> list[float]: ...


class SentenceTransformerEmbedder:
    def __init__(self, model_name: str, download_enabled: bool = True):
        self.model_name = model_name
        self.download_enabled = download_enabled
        self._model = None

    def _load(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
            except ImportError as exc:
                raise RuntimeError("Sentence Transformers is not installed. Install requirements.txt first.") from exc
            try:
                self._model = SentenceTransformer(
                    self.model_name,
                    local_files_only=not self.download_enabled,
                    device="cpu",
                )
            except Exception as exc:
                if not self.download_enabled:
                    raise RuntimeError(
                        f"Embedding model '{self.model_name}' is not cached locally. "
                        "Enable model download or download it once while online."
                    ) from exc
                raise RuntimeError(f"Unable to initialize embedding model '{self.model_name}': {exc}") from exc
        return self._model

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        vectors = self._load().encode(texts, normalize_embeddings=True, convert_to_numpy=True)
        return vectors.tolist()

    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]
