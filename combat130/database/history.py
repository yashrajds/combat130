"""Small, versioned SQLite scan history store."""
from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from .paths import default_data_dir


class ScanHistory:
    def __init__(self, database: str | Path | None = None) -> None:
        self.path = Path(database) if database else default_data_dir() / "history.sqlite3"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript("""
                CREATE TABLE IF NOT EXISTS scan_history (
                    id INTEGER PRIMARY KEY,
                    started_utc TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
                    roots_json TEXT NOT NULL,
                    scanned INTEGER NOT NULL,
                    detection_count INTEGER NOT NULL,
                    error_count INTEGER NOT NULL,
                    cancelled INTEGER NOT NULL,
                    details_json TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS quarantine (
                    id TEXT PRIMARY KEY,
                    original_path TEXT NOT NULL,
                    vault_path TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    created_utc TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
                    state TEXT NOT NULL DEFAULT 'stored'
                );
            """)

    @contextmanager
    def _connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.execute("PRAGMA foreign_keys=ON")
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def add_scan(self, roots, summary) -> int:
        records = [dict(path=r.path, status=r.status, sha256=r.sha256,
                        signature_name=r.signature_name, classification=r.classification,
                        findings=[dict(rule_id=f.rule_id, description=f.description, points=f.points)
                                  for f in r.findings], error=r.error)
                   for r in summary.detections + summary.errors]
        with self._connect() as db:
            cursor = db.execute("""INSERT INTO scan_history
                (roots_json, scanned, detection_count, error_count, cancelled, details_json)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (json.dumps([str(x) for x in roots]), summary.scanned, len(summary.detections),
                 len(summary.errors), int(summary.cancelled), json.dumps(records)))
            return int(cursor.lastrowid)

    def recent(self, limit: int = 100):
        with self._connect() as db:
            return db.execute("SELECT id, started_utc, roots_json, scanned, detection_count, error_count, cancelled FROM scan_history ORDER BY id DESC LIMIT ?", (limit,)).fetchall()

    def details(self, scan_id: int):
        with self._connect() as db:
            row = db.execute("SELECT details_json FROM scan_history WHERE id=?", (scan_id,)).fetchone()
        return json.loads(row[0]) if row else []
