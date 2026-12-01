import json
import os
import sqlite3
import threading
import time
from typing import Optional

import numpy as np

from . import config


_LOCKS: dict[str, threading.Lock] = {}
_LOCKS_GUARD = threading.Lock()


def video_lock(video_id: str) -> threading.Lock:
    with _LOCKS_GUARD:
        if video_id not in _LOCKS:
            _LOCKS[video_id] = threading.Lock()
        return _LOCKS[video_id]


def _connect() -> sqlite3.Connection:
    os.makedirs(config.DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(config.DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    conn = _connect()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS videos (
                id TEXT PRIMARY KEY,
                url TEXT NOT NULL,
                title TEXT,
                duration REAL,
                chapters TEXT,
                state TEXT NOT NULL,
                error TEXT,
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id TEXT NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
                idx INTEGER NOT NULL,
                text TEXT NOT NULL,
                start REAL NOT NULL,
                end REAL NOT NULL,
                embedding BLOB NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_chunks_video ON chunks(video_id);
            CREATE TABLE IF NOT EXISTS locks (
                video_id TEXT PRIMARY KEY,
                acquired_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS wiki_pages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id TEXT NOT NULL REFERENCES videos(id) ON DELETE CASCADE,
                title TEXT NOT NULL,
                parent TEXT,
                content TEXT NOT NULL,
                section_order INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_wiki_pages_video ON wiki_pages(video_id);
            """
        )
        # migrate: add wiki_toc column if missing
        try:
            conn.execute("ALTER TABLE videos ADD COLUMN wiki_toc TEXT")
        except sqlite3.OperationalError:
            pass
        conn.commit()
    finally:
        conn.close()


def now() -> float:
    return time.time()


def get_video(video_id: str) -> Optional[dict]:
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT * FROM videos WHERE id = ?", (video_id,)
        ).fetchone()
        if row is None:
            return None
        return dict(row)
    finally:
        conn.close()


def upsert_video(video_id: str, url: str) -> None:
    conn = _connect()
    try:
        existing = conn.execute(
            "SELECT id FROM videos WHERE id = ?", (video_id,)
        ).fetchone()
        t = now()
        if existing:
            conn.execute(
                "UPDATE videos SET url=?, updated_at=? WHERE id=?",
                (url, t, video_id),
            )
        else:
            conn.execute(
                "INSERT INTO videos (id,url,state,created_at,updated_at) VALUES (?,?,?,?,?)",
                (video_id, url, "new", t, t),
            )
        conn.commit()
    finally:
        conn.close()


def set_state(video_id: str, state: str, error: Optional[str] = None) -> None:
    conn = _connect()
    try:
        conn.execute(
            "UPDATE videos SET state=?, error=?, updated_at=? WHERE id=?",
            (state, error, now(), video_id),
        )
        conn.commit()
    finally:
        conn.close()


def update_metadata(video_id: str, title: str, duration: Optional[float],
                    chapters) -> None:
    conn = _connect()
    try:
        conn.execute(
            "UPDATE videos SET title=?, duration=?, chapters=?, updated_at=? WHERE id=?",
            (title, duration, json.dumps(chapters) if chapters is not None else None,
             now(), video_id),
        )
        conn.commit()
    finally:
        conn.close()


def store_index(video_id: str, chunks: list, embeddings: list) -> None:
    conn = _connect()
    try:
        conn.execute("DELETE FROM chunks WHERE video_id = ?", (video_id,))
        for i, (c, emb) in enumerate(zip(chunks, embeddings)):
            arr = np.asarray(emb, dtype=np.float32)
            conn.execute(
                "INSERT INTO chunks (video_id, idx, text, start, end, embedding) "
                "VALUES (?,?,?,?,?,?)",
                (video_id, i, c["text"], float(c["start"]), float(c["end"]),
                 arr.tobytes()),
            )
        conn.commit()
    finally:
        conn.close()


def get_chunks(video_id: str) -> list:
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT idx, text, start, end, embedding FROM chunks "
            "WHERE video_id = ? ORDER BY idx",
            (video_id,),
        ).fetchall()
        out = []
        for r in rows:
            out.append(
                {
                    "idx": r["idx"],
                    "text": r["text"],
                    "start": r["start"],
                    "end": r["end"],
                    "embedding": np.frombuffer(r["embedding"], dtype=np.float32),
                }
            )
        return out
    finally:
        conn.close()


def chunk_count(video_id: str) -> int:
    conn = _connect()
    try:
        return conn.execute(
            "SELECT COUNT(*) FROM chunks WHERE video_id = ?", (video_id,)
        ).fetchone()[0]
    finally:
        conn.close()


def set_wiki_toc(video_id: str, toc: list) -> None:
    conn = _connect()
    try:
        conn.execute(
            "UPDATE videos SET wiki_toc=?, updated_at=? WHERE id=?",
            (json.dumps(toc), now(), video_id),
        )
        conn.commit()
    finally:
        conn.close()


def get_wiki_toc(video_id: str):
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT wiki_toc FROM videos WHERE id = ?", (video_id,)
        ).fetchone()
        if row is None or not row["wiki_toc"]:
            return None
        return json.loads(row["wiki_toc"])
    finally:
        conn.close()


def store_wiki_pages(video_id: str, pages: list) -> None:
    conn = _connect()
    try:
        conn.execute("DELETE FROM wiki_pages WHERE video_id = ?", (video_id,))
        for i, p in enumerate(pages):
            conn.execute(
                "INSERT INTO wiki_pages (video_id, title, parent, content, section_order) "
                "VALUES (?,?,?,?,?)",
                (video_id, p["title"], p.get("parent"), p["content"], i),
            )
        conn.commit()
    finally:
        conn.close()


def get_wiki_pages(video_id: str) -> list:
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT title, parent, content, section_order FROM wiki_pages "
            "WHERE video_id = ? ORDER BY section_order",
            (video_id,),
        ).fetchall()
        return [
            {"title": r["title"], "parent": r["parent"], "content": r["content"],
             "order": r["section_order"]}
            for r in rows
        ]
    finally:
        conn.close()


def delete_video(video_id: str) -> None:
    conn = _connect()
    try:
        conn.execute("DELETE FROM chunks WHERE video_id = ?", (video_id,))
        conn.execute("DELETE FROM wiki_pages WHERE video_id = ?", (video_id,))
        conn.execute("DELETE FROM videos WHERE id = ?", (video_id,))
        conn.commit()
    finally:
        conn.close()


def has_wiki(video_id: str) -> bool:
    return get_wiki_toc(video_id) is not None
