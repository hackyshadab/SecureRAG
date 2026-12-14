"""Persistent ChromaDB adapter with mandatory workspace metadata filters."""
from __future__ import annotations

from pathlib import Path
from typing import Any


class ChromaVectorStore:
    def __init__(self, persist_directory: Path | str, client: Any = None, collection_name: str = "securerag_chunks",
                 embedding_model: str | None = None):
        self.persist_directory = Path(persist_directory)
        if client is None:
            try:
                import chromadb
            except ImportError as exc:
                raise RuntimeError("ChromaDB is not installed. Install requirements.txt first.") from exc
            self.persist_directory.mkdir(parents=True, exist_ok=True)
            client = chromadb.PersistentClient(path=str(self.persist_directory))
        self.client = client
        collection_metadata = {"hnsw:space": "cosine", "description": "SecureRAG workspace-scoped chunks"}
        if embedding_model:
            collection_metadata["embedding_model"] = embedding_model
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata=collection_metadata,
        )
        if embedding_model:
            existing_metadata = dict(getattr(self.collection, "metadata", None) or {})
            existing_model = existing_metadata.get("embedding_model")
            if existing_model and existing_model != embedding_model:
                raise RuntimeError(
                    f"This ChromaDB index uses embedding model '{existing_model}', not '{embedding_model}'. "
                    "Use the original model or create a fresh data directory and re-upload documents to re-index."
                )
            if not existing_model:
                existing_metadata["embedding_model"] = embedding_model
                self.collection.modify(metadata=existing_metadata)

    def add_chunks(
        self,
        workspace_id: str,
        document_id: str,
        filename: str,
        chunks: list[Any],
        embeddings: list[list[float]],
    ) -> list[str]:
        if len(chunks) != len(embeddings):
            raise ValueError("Each chunk must have exactly one embedding")
        if not chunks:
            return []
        import uuid

        ids = [str(uuid.uuid4()) for _ in chunks]
        metadatas = [
            {
                "workspace_id": workspace_id,
                "document_id": document_id,
                "filename": filename,
                "page_number": int(chunk.page_number),
                "chunk_index": int(chunk.chunk_index),
            }
            for chunk in chunks
        ]
        self.collection.add(
            ids=ids,
            documents=[chunk.text for chunk in chunks],
            embeddings=embeddings,
            metadatas=metadatas,
        )
        return ids

    def query(self, workspace_id: str, embedding: list[float], top_k: int = 5) -> list[dict[str, Any]]:
        if not workspace_id:
            raise ValueError("workspace_id is required for vector retrieval")
        result = self.collection.query(
            query_embeddings=[embedding],
            n_results=top_k,
            where={"workspace_id": workspace_id},
            include=["documents", "metadatas", "distances"],
        )
        docs = (result.get("documents") or [[]])[0]
        metas = (result.get("metadatas") or [[]])[0]
        distances = (result.get("distances") or [[]])[0]
        ids = (result.get("ids") or [[]])[0]
        items = []
        for index, document in enumerate(docs):
            items.append(
                {
                    "id": ids[index] if index < len(ids) else None,
                    "text": document,
                    "metadata": metas[index] if index < len(metas) else {},
                    "distance": float(distances[index]) if index < len(distances) else None,
                }
            )
        return items

    def delete_document(self, workspace_id: str, document_id: str) -> None:
        self.collection.delete(where={"$and": [{"workspace_id": workspace_id}, {"document_id": document_id}]})

    def count_workspace(self, workspace_id: str) -> int:
        # Chroma's get(where=...) applies the filter server-side in the vector store.
        result = self.collection.get(where={"workspace_id": workspace_id}, include=["metadatas"])
        return len(result.get("ids", []))

    def heartbeat(self) -> bool:
        try:
            self.client.heartbeat()
            return True
        except Exception:
            return False
