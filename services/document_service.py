"""End-to-end document ingestion and deletion service."""
from __future__ import annotations

import hashlib
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from core.document_loader import load_document
from core.text_chunker import chunk_pages
from utils.file_validation import safe_display_filename


class DuplicateDocumentError(ValueError):
    pass


class SensitiveContentBlocked(ValueError):
    pass


class DocumentService:
    def __init__(self, settings: Any, metadata_store: Any, embedder: Any, vector_store: Any,
                 access_control: Any, injection_detector: Any, sensitive_scanner: Any, security_logger: Any):
        self.settings = settings
        self.metadata_store = metadata_store
        self.embedder = embedder
        self.vector_store = vector_store
        self.access_control = access_control
        self.injection_detector = injection_detector
        self.sensitive_scanner = sensitive_scanner
        self.security_logger = security_logger

    @staticmethod
    def _workspace_folder(documents_dir: Path, workspace_id: str) -> Path:
        # Hash the workspace capability before using it in a filesystem path.
        folder_name = hashlib.sha256(workspace_id.encode("utf-8")).hexdigest()
        return documents_dir / folder_name

    def ingest(self, workspace_id: str, filename: str, content: bytes) -> dict[str, Any]:
        self.access_control.validate_workspace(workspace_id)
        safe_name = safe_display_filename(filename)
        digest = hashlib.sha256(content).hexdigest()
        duplicate = self.metadata_store.find_duplicate(workspace_id, digest)
        if duplicate:
            raise DuplicateDocumentError(f"'{safe_name}' is already present in this workspace")

        extracted = load_document(safe_name, content, self.settings.max_file_mb, self.settings.max_pdf_pages)
        joined_text = "\n\n".join(page.text for page in extracted.pages)
        injection = self.injection_detector.scan(joined_text)
        if injection.detected:
            self.security_logger.log_event(
                workspace_id, "prompt_injection_detected", "medium",
                {"filename": safe_name, "heuristics": list(injection.patterns), "policy": "untrusted_document"},
            )
        sensitive = self.sensitive_scanner.scan(joined_text)
        if sensitive.detected:
            self.security_logger.log_event(
                workspace_id, "sensitive_data_detected", "high",
                {"filename": safe_name, "categories": list(sensitive.categories), "count": sum(sensitive.counts.values()),
                 "policy": self.settings.sensitive_policy},
            )
            if self.settings.sensitive_policy == "block":
                raise SensitiveContentBlocked(
                    "Document contains sensitive patterns and was blocked by the current policy."
                )
            if self.settings.sensitive_policy == "redact":
                extracted_pages = [
                    type(page)(page.page_number, self.sensitive_scanner.redact(page.text, sensitive.categories))
                    for page in extracted.pages
                ]
            else:
                extracted_pages = list(extracted.pages)
        else:
            extracted_pages = list(extracted.pages)

        chunks = chunk_pages(extracted_pages, self.settings.chunk_size, self.settings.chunk_overlap)
        if not chunks:
            raise ValueError("Document did not produce any searchable text chunks")
        embeddings = self.embedder.embed_texts([chunk.text for chunk in chunks])
        if len(embeddings) != len(chunks):
            raise RuntimeError("Embedding model returned an unexpected number of vectors")

        document_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        workspace_folder = self._workspace_folder(self.settings.documents_dir, workspace_id)
        workspace_folder.mkdir(parents=True, exist_ok=True)
        processed_path = workspace_folder / f"{document_id}.txt"
        # Only sanitized extracted text is persisted; original uploaded bytes are discarded.
        sanitized_text = "\n\n".join(page.text for page in extracted_pages)
        processed_path.write_text(sanitized_text, encoding="utf-8")
        document = {
            "id": document_id, "workspace_id": workspace_id, "filename": safe_name,
            "file_type": extracted.file_type, "sha256": digest, "created_at": created_at,
            "status": "processing", "chunks": 0, "processed_path": str(processed_path),
        }
        vector_attempted = False
        try:
            self.metadata_store.create_document(document)
            vector_attempted = True
            self.vector_store.add_chunks(workspace_id, document_id, safe_name, chunks, embeddings)
            self.metadata_store.update_document_status(document_id, workspace_id, "processed", len(chunks))
        except Exception:
            if vector_attempted:
                try:
                    self.vector_store.delete_document(workspace_id, document_id)
                except Exception:
                    pass
            self.metadata_store.delete_document(document_id, workspace_id)
            processed_path.unlink(missing_ok=True)
            raise
        self.security_logger.log_event(
            workspace_id, "document_processed", "info",
            {"document_id": document_id, "filename": safe_name, "count": len(chunks),
             "policy": self.settings.sensitive_policy},
        )
        return self.metadata_store.get_document(document_id, workspace_id) or document

    def delete(self, workspace_id: str, document_id: str) -> None:
        document = self.access_control.require_document(workspace_id, document_id)
        self.vector_store.delete_document(workspace_id, document_id)
        # Derive the only deletable path from validated identifiers; never unlink a DB-supplied path.
        expected_path = self._workspace_folder(self.settings.documents_dir, workspace_id) / f"{document_id}.txt"
        try:
            stored_path = Path(document.get("processed_path", "")).resolve()
            if stored_path != expected_path.resolve():
                self.security_logger.log_event(
                    workspace_id, "storage_path_mismatch", "high",
                    {"document_id": document_id, "reason": "stored_path_does_not_match_workspace_path"},
                )
        except (OSError, RuntimeError):
            self.security_logger.log_event(
                workspace_id, "storage_path_mismatch", "high",
                {"document_id": document_id, "reason": "stored_path_invalid"},
            )
        expected_path.unlink(missing_ok=True)
        self.metadata_store.delete_document(document_id, workspace_id)
        self.security_logger.log_event(workspace_id, "document_deleted", "info", {"document_id": document_id})
