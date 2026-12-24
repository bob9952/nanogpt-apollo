"""Lightweight SQLite conversation memory for multi-turn follow-up questions."""

import sqlite3
import threading
from datetime import UTC, datetime
from pathlib import Path

MAX_STORED_TURNS_PER_THREAD = 8


class ThreadMemoryStore:
    """Thread-safe SQLite turn store (persists to disk or ':memory:' when db_path is None)."""

    def __init__(self, db_path: Path | str | None = None, *, max_turns: int = MAX_STORED_TURNS_PER_THREAD):
        self.max_turns = max(1, int(max_turns))
        self._lock = threading.Lock()
        self._mem_conn: sqlite3.Connection | None = None
        if db_path is None or str(db_path) == ":memory:":
            self.db_path: Path | None = None
            self._mem_conn = sqlite3.connect(":memory:", check_same_thread=False)
            self._mem_conn.row_factory = sqlite3.Row
            self._init_schema(self._mem_conn)
        else:
            self.db_path = Path(db_path)
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            with self._connect() as conn:
                self._init_schema(conn)

    def _connect(self) -> sqlite3.Connection:
        if self._mem_conn is not None:
            return self._mem_conn
        assert self.db_path is not None
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.row_factory = sqlite3.Row
        return conn

    @staticmethod
    def _init_schema(conn: sqlite3.Connection) -> None:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS thread_turns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                thread_id TEXT NOT NULL,
                created_at TEXT NOT NULL,
                ver TEXT,
                query TEXT NOT NULL,
                standalone_query TEXT NOT NULL,
                answer TEXT NOT NULL
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_thread_turns_tid ON thread_turns(thread_id, id)")
        conn.commit()

    def recent_turns(self, thread_id: str | None, *, limit: int = 3) -> list[dict[str, str]]:
        tid = (thread_id or "").strip()
        if not tid or limit <= 0:
            return []
        with self._lock:
            conn = self._connect()
            try:
                rows = conn.execute(
                    """
                    SELECT query, standalone_query, answer, COALESCE(ver, '') AS ver
                    FROM thread_turns
                    WHERE thread_id = ?
                    ORDER BY id DESC
                    LIMIT ?
                    """,
                    (tid, int(limit)),
                ).fetchall()
            finally:
                if self._mem_conn is None:
                    conn.close()
        return [dict(r) for r in reversed(rows)]

    def append_turn(
        self,
        thread_id: str | None,
        *,
        query: str,
        standalone_query: str,
        answer: str,
        ver: str | None = None,
    ) -> None:
        tid = (thread_id or "").strip()
        if not tid or not query.strip() or not answer.strip():
            return
        now = datetime.now(UTC).isoformat()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO thread_turns (thread_id, created_at, ver, query, standalone_query, answer)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (tid, now, (ver or "").strip(), query.strip(), standalone_query.strip(), answer.strip()[:2000]),
                )
                conn.execute(
                    """
                    DELETE FROM thread_turns
                    WHERE thread_id = ?
                      AND id NOT IN (
                          SELECT id FROM thread_turns WHERE thread_id = ? ORDER BY id DESC LIMIT ?
                      )
                    """,
                    (tid, tid, self.max_turns),
                )
                conn.commit()
            finally:
                if self._mem_conn is None:
                    conn.close()

    def clear_thread(self, thread_id: str | None) -> int:
        tid = (thread_id or "").strip()
        if not tid:
            return 0
        with self._lock:
            conn = self._connect()
            try:
                cur = conn.execute("DELETE FROM thread_turns WHERE thread_id = ?", (tid,))
                conn.commit()
                return cur.rowcount
            finally:
                if self._mem_conn is None:
                    conn.close()
