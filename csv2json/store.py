'''SQLite-backed run history for csv2json.'''
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = '''
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    target TEXT NOT NULL,
    row_count INTEGER NOT NULL CHECK (row_count >= 0),
    created_at TEXT NOT NULL
)
'''


def connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.execute(SCHEMA)
    connection.commit()
    return connection


def record_run(
    path: Path,
    *,
    source: Path,
    target: Path,
    row_count: int,
    created_at: str | None = None,
) -> int:
    if row_count < 0:
        raise ValueError('row_count must be zero or greater')
    timestamp = created_at or datetime.now(timezone.utc).isoformat(timespec='seconds')
    connection = connect(path)
    try:
        cursor = connection.execute(
            'INSERT INTO runs (source, target, row_count, created_at) VALUES (?, ?, ?, ?)',
            (str(source), str(target), row_count, timestamp),
        )
        connection.commit()
        return int(cursor.lastrowid)
    finally:
        connection.close()


def recent_runs(path: Path, limit: int = 5) -> list[dict[str, object]]:
    if limit < 1:
        raise ValueError('limit must be at least 1')
    connection = connect(path)
    try:
        rows = connection.execute(
            'SELECT id, source, target, row_count, created_at FROM runs ORDER BY id DESC LIMIT ?',
            (limit,),
        ).fetchall()
    finally:
        connection.close()
    return [
        {
            'id': row[0],
            'source': row[1],
            'target': row[2],
            'row_count': row[3],
            'created_at': row[4],
        }
        for row in rows
    ]
