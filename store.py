#!/usr/bin/env python3
'''SQLite run history used by the wrapdoc command.'''
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = '''
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_path TEXT NOT NULL,
    width INTEGER NOT NULL CHECK (width >= 20),
    source_lines INTEGER NOT NULL CHECK (source_lines >= 0),
    output_lines INTEGER NOT NULL CHECK (output_lines >= 0),
    created_at TEXT NOT NULL
);
'''

class RunStore:
    '''Store and query wrapping runs in a local SQLite database.'''

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        if str(self.path) != ':memory:':
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path)
        self.connection.row_factory = sqlite3.Row
        self.connection.executescript(SCHEMA)
        self.connection.commit()

    def __enter__(self) -> RunStore:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def close(self) -> None:
        self.connection.close()

    def record(self, source_path: str, width: int, source_lines: int, output_lines: int) -> int:
        created_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        cursor = self.connection.execute(
            '''
            INSERT INTO runs
                (source_path, width, source_lines, output_lines, created_at)
            VALUES (?, ?, ?, ?, ?)
            ''',
            (source_path, width, source_lines, output_lines, created_at),
        )
        self.connection.commit()
        return int(cursor.lastrowid)

    def recent(self, limit: int = 10) -> list[sqlite3.Row]:
        if limit < 1:
            raise ValueError('limit must be positive')
        cursor = self.connection.execute(
            '''
            SELECT id, source_path, width, source_lines, output_lines, created_at
            FROM runs
            ORDER BY id DESC
            LIMIT ?
            ''',
            (limit,),
        )
        return list(cursor.fetchall())

    def total(self) -> int:
        row = self.connection.execute('SELECT COUNT(*) AS count FROM runs').fetchone()
        return int(row['count'])
