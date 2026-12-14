"""Structured security-event logging without recording document contents."""
from __future__ import annotations

import hashlib
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class SecurityLogger:
    ALLOWED_DETAIL_KEYS = {
        "reason", "categories", "count", "document_id", "filename", "source_count",
        "heuristics", "policy", "query_blocked", "workspace_hint", "status",
    }

    def __init__(self, metadata_store: Any, logs_dir: Path | str):
        self.metadata_store = metadata_store
        self.logs_dir = Path(logs_dir)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.event_file = self.logs_dir / "security_events.jsonl"
        self.logger = logging.getLogger("securerag.security")

    def log_event(
        self,
        workspace_id: str | None,
        event_type: str,
        severity: str = "info",
        details: dict[str, Any] | None = None,
    ) -> None:
        safe_details = {key: value for key, value in (details or {}).items() if key in self.ALLOWED_DETAIL_KEYS}
        event = {
            "workspace_id": workspace_id,
            "event_type": str(event_type)[:80],
            "severity": severity if severity in {"info", "low", "medium", "high", "critical"} else "info",
            "details": safe_details,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        self.metadata_store.add_security_event(event)
        try:
            # Do not copy the workspace capability into the shareable JSONL audit file.
            file_event = dict(event)
            workspace_ref = hashlib.sha256(workspace_id.encode("utf-8")).hexdigest()[:12] if workspace_id else None
            file_event.pop("workspace_id", None)
            file_event["workspace_ref"] = workspace_ref
            with self.event_file.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(file_event, ensure_ascii=False) + "\n")
        except OSError:
            self.logger.exception("Unable to write security event file")
        self.logger.info("security_event type=%s severity=%s", event["event_type"], event["severity"])
