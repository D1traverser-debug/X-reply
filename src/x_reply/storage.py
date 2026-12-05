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
