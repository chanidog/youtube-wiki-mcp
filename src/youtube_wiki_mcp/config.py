import os
import sqlite3
import json as _json

DATA_DIR = os.environ.get(
    "YOUTUBE_WIKI_DATA_DIR",
    os.path.expanduser("~/.local/share/youtube-wiki-mcp"),
)
DB_PATH = os.path.join(DATA_DIR, "index.db")

def _load_go_key() -> str:
    k = os.environ.get("OPENCODE_API_KEY", "")
    if k:
        return k
    # best-effort fallback: OpenCode's stored credential
    db = os.path.expanduser("~/.local/share/opencode/opencode.db")
    if os.path.exists(db):
        try:
            conn = sqlite3.connect(db)
            row = conn.execute(
                "SELECT value FROM credential WHERE integration_id='opencode-go' AND active=1"
            ).fetchone()
            conn.close()
            if row:
                v = _json.loads(row[0])
                if isinstance(v, dict) and v.get("key"):
                    return v["key"]
        except Exception:
            pass
    return ""

GO_BASE = os.environ.get(
    "OPENCODE_INFERENCE_BASE", "https://opencode.ai/inference/go/openai/v1"
)
GO_KEY = _load_go_key()
MODEL = os.environ.get("YOUTUBE_WIKI_MODEL", "hy4-flash")
EMBED_MODEL = os.environ.get("YOUTUBE_WIKI_EMBED_MODEL", "text-embedding-3-small")

TOP_K = int(os.environ.get("YOUTUBE_WIKI_TOP_K", "8"))
CHUNK_WORDS = int(os.environ.get("YOUTUBE_WIKI_CHUNK_WORDS", "300"))
USER_AGENT = "youtube-wiki-mcp/0.1"
SESSION_ID = None  # set lazily
