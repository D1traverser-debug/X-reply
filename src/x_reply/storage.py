"""Small SQLite ledger for deduplication and auditable state."""

import sqlite3
from pathlib import Path


class ReplyLedger:
    def __init__(self, database_path: str):
        self.database_path = database_path
        Path(database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute(
                """CREATE TABLE IF NOT EXISTS posts (
                    post_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    reply_id TEXT,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )"""
            )

    def _connect(self):
        return sqlite3.connect(self.database_path)

    def seen(self, post_id: str) -> bool:
        with self._connect() as db:
            return db.execute("SELECT 1 FROM posts WHERE post_id = ?", (post_id,)).fetchone() is not None

    def mark(self, post_id: str, status: str, reply_id: str | None = None) -> None:
        with self._connect() as db:
            db.execute(
                """INSERT INTO posts(post_id, status, reply_id)
                   VALUES (?, ?, ?)
                   ON CONFLICT(post_id) DO UPDATE SET
                     status=excluded.status,
                     reply_id=excluded.reply_id,
                     updated_at=CURRENT_TIMESTAMP""",
                (post_id, status, reply_id),
            )


"""Persistent, public-ID-only deduplication state for scheduled discovery."""

import json
import os
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path


class JsonDiscoveryLedger:
    def __init__(self, path: str, retention_days: int = 7):
        self.path = Path(path)
        self.retention = timedelta(days=retention_days)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._items: dict[str, str] = {}
        if self.path.exists():
            try:
                payload = json.loads(self.path.read_text(encoding="utf-8"))
                items = payload.get("seen", {})
                if isinstance(items, dict):
                    self._items = {
                        str(post_id): str(timestamp)
                        for post_id, timestamp in items.items()
                        if isinstance(post_id, str) and isinstance(timestamp, str)
                    }
            except (OSError, ValueError, AttributeError):
                raise RuntimeError("Discovery state is unreadable; refusing to reset deduplication history")

    def seen(self, post_id: str) -> bool:
        return post_id in self._items

    def mark(self, post_id: str, *, now: datetime | None = None) -> None:
        instant = now or datetime.now(timezone.utc)
        if instant.tzinfo is None:
            raise ValueError("state timestamps must be timezone-aware")
        self._items[post_id] = instant.astimezone(timezone.utc).isoformat()

    def save(self, *, now: datetime | None = None) -> None:
        instant = now or datetime.now(timezone.utc)
        cutoff = instant.astimezone(timezone.utc) - self.retention
        kept: dict[str, str] = {}
        for post_id, value in self._items.items():
            try:
                timestamp = datetime.fromisoformat(value)
            except ValueError:
                continue
            if timestamp.tzinfo is not None and timestamp >= cutoff:
                kept[post_id] = value
        payload = {
            "schema_version": 1,
            "updated_at": instant.astimezone(timezone.utc).isoformat(),
            "seen": kept,
        }
        fd, temporary = tempfile.mkstemp(dir=str(self.path.parent), prefix=".discovery-state-")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(payload, stream, ensure_ascii=False, indent=2, sort_keys=True)
                stream.write("\n")
            os.replace(temporary, self.path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
        self._items = kept
