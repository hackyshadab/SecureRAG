"""SQLite metadata and security-event persistence."""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any


class MetadataStore:
    def __init__(self, database_path: Path | str):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=15)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 15000")
        return connection

    @contextmanager
    def _connection(self):
        connection = self._connect()
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self._connection() as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    id TEXT PRIMARY KEY,
                    workspace_id TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    file_type TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    status TEXT NOT NULL,
                    chunks INTEGER NOT NULL DEFAULT 0,
                    processed_path TEXT NOT NULL,
                    UNIQUE(workspace_id, sha256)
                );
                CREATE INDEX IF NOT EXISTS idx_documents_workspace ON documents(workspace_id, created_at DESC);
                CREATE TABLE IF NOT EXISTS security_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    workspace_id TEXT,
                    event_type TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    details_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_events_workspace ON security_events(workspace_id, created_at DESC);
                """
            )

    @staticmethod
    def _document(row: sqlite3.Row | None) -> dict[str, Any] | None:
        return dict(row) if row else None

    def create_document(self, document: dict[str, Any]) -> None:
        with self._connection() as connection:
            connection.execute(
                """INSERT INTO documents
                (id, workspace_id, filename, file_type, sha256, created_at, status, chunks, processed_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    document["id"], document["workspace_id"], document["filename"], document["file_type"],
                    document["sha256"], document["created_at"], document.get("status", "processing"),
                    document.get("chunks", 0), document["processed_path"],
                ),
            )

    def update_document_status(self, document_id: str, workspace_id: str, status: str, chunks: int = 0) -> None:
        with self._connection() as connection:
            connection.execute(
                "UPDATE documents SET status=?, chunks=? WHERE id=? AND workspace_id=?",
                (status, chunks, document_id, workspace_id),
            )

    def get_document(self, document_id: str, workspace_id: str) -> dict[str, Any] | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM documents WHERE id=? AND workspace_id=?", (document_id, workspace_id)
            ).fetchone()
            return self._document(row)

    def find_duplicate(self, workspace_id: str, sha256: str) -> dict[str, Any] | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM documents WHERE workspace_id=? AND sha256=?", (workspace_id, sha256)
            ).fetchone()
            return self._document(row)

    def list_documents(self, workspace_id: str, search: str = "") -> list[dict[str, Any]]:
        query = "SELECT * FROM documents WHERE workspace_id=?"
        params: list[Any] = [workspace_id]
        if search.strip():
            query += " AND filename LIKE ? ESCAPE '\\'"
            escaped = search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            params.append(f"%{escaped}%")
        query += " ORDER BY created_at DESC"
        with self._connection() as connection:
            return [dict(row) for row in connection.execute(query, params).fetchall()]

    def delete_document(self, document_id: str, workspace_id: str) -> None:
        with self._connection() as connection:
            connection.execute("DELETE FROM documents WHERE id=? AND workspace_id=?", (document_id, workspace_id))

    def add_security_event(self, event: dict[str, Any]) -> None:
        with self._connection() as connection:
            connection.execute(
                """INSERT INTO security_events (workspace_id, event_type, severity, details_json, created_at)
                VALUES (?, ?, ?, ?, ?)""",
                (
                    event.get("workspace_id"), event["event_type"], event["severity"],
                    json.dumps(event.get("details", {}), ensure_ascii=False), event["created_at"],
                ),
            )

    def list_security_events(self, workspace_id: str, limit: int = 100) -> list[dict[str, Any]]:
        with self._connection() as connection:
            rows = connection.execute(
                "SELECT * FROM security_events WHERE workspace_id=? ORDER BY created_at DESC LIMIT ?",
                (workspace_id, max(1, min(int(limit), 500))),
            ).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["details"] = json.loads(item.pop("details_json"))
            result.append(item)
        return result

    def dashboard_stats(self, workspace_id: str) -> dict[str, int]:
        with self._connection() as connection:
            row = connection.execute(
                """SELECT COUNT(*) AS total,
                SUM(CASE WHEN status='processed' THEN 1 ELSE 0 END) AS processed,
                COALESCE(SUM(chunks), 0) AS chunks
                FROM documents WHERE workspace_id=?""",
                (workspace_id,),
            ).fetchone()
            events = connection.execute(
                "SELECT COUNT(*) AS total FROM security_events WHERE workspace_id=?", (workspace_id,)
            ).fetchone()["total"]
        return {"documents": int(row["total"] or 0), "processed": int(row["processed"] or 0),
                "chunks": int(row["chunks"] or 0), "security_events": int(events or 0)}
