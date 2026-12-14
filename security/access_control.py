"""Backend workspace and document ownership validation."""
from __future__ import annotations

import re
from typing import Any


WORKSPACE_PATTERN = re.compile(r"^[A-Za-z0-9_-]{16,64}$")
DOCUMENT_ID_PATTERN = re.compile(r"^[0-9a-fA-F-]{36}$")


class AccessDenied(PermissionError):
    pass


class AccessController:
    def __init__(self, metadata_store: Any, security_logger: Any = None):
        self.metadata_store = metadata_store
        self.security_logger = security_logger

    def validate_workspace(self, workspace_id: str) -> None:
        if not isinstance(workspace_id, str) or not WORKSPACE_PATTERN.fullmatch(workspace_id):
            raise AccessDenied("Invalid workspace context")

    def can_access_document(self, workspace_id: str, document_id: str) -> bool:
        try:
            self.validate_workspace(workspace_id)
        except AccessDenied:
            return False
        if not isinstance(document_id, str) or not DOCUMENT_ID_PATTERN.fullmatch(document_id):
            return False
        return self.metadata_store.get_document(document_id, workspace_id) is not None

    def require_document(self, workspace_id: str, document_id: str) -> dict[str, Any]:
        self.validate_workspace(workspace_id)
        if not isinstance(document_id, str) or not DOCUMENT_ID_PATTERN.fullmatch(document_id):
            self._log_denied(workspace_id, "invalid_document_id")
            raise AccessDenied("Document is not available in this workspace")
        document = self.metadata_store.get_document(document_id, workspace_id)
        if document is None:
            self._log_denied(workspace_id, "cross_workspace_or_missing_document")
            raise AccessDenied("Document is not available in this workspace")
        return document

    def log_denied(self, workspace_id: str, reason: str) -> None:
        self._log_denied(workspace_id, reason)

    def _log_denied(self, workspace_id: str, reason: str) -> None:
        if self.security_logger:
            self.security_logger.log_event(
                workspace_id=workspace_id,
                event_type="access_denied",
                severity="high",
                details={"reason": reason},
            )
