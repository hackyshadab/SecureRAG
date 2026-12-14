"""Workspace-filtered retrieval plus independent metadata ownership checks."""
from __future__ import annotations

from typing import Any


class SecureRetriever:
    def __init__(self, vector_store: Any, access_control: Any):
        self.vector_store = vector_store
        self.access_control = access_control

    def retrieve(self, workspace_id: str, query_embedding: list[float], top_k: int = 5) -> list[dict[str, Any]]:
        self.access_control.validate_workspace(workspace_id)
        raw_items = self.vector_store.query(workspace_id, query_embedding, top_k=top_k)
        permitted: list[dict[str, Any]] = []
        for item in raw_items:
            metadata = item.get("metadata") or {}
            document_id = metadata.get("document_id")
            # Defense in depth: don't trust vector metadata as the sole access decision.
            if metadata.get("workspace_id") != workspace_id or not document_id:
                self.access_control.log_denied(workspace_id, "vector_workspace_metadata_mismatch")
                continue
            if not self.access_control.can_access_document(workspace_id, document_id):
                self.access_control.log_denied(workspace_id, "vector_document_not_owned")
                continue
            permitted.append(item)
        return permitted
