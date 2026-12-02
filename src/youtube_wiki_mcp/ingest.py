import glob
import json
import os
import re
import sys
import subprocess
import tempfile
import time
import urllib.parse

from . import config
from . import store


def normalize_video_id(inp: str) -> str:
    inp = (inp or "").strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", inp):
        return inp
    parsed = urllib.parse.urlparse(inp)
    host = (parsed.hostname or "").lower()
    if "youtube.com" in host or "youtu.be" in host:
        if parsed.path.startswith("/watch"):
            qs = urllib.parse.parse_qs(parsed.query)
            vid = (qs.get("v") or [None])[0]
            if vid and re.fullmatch(r"[A-Za-z0-9_-]{11}", vid):
                return vid
        m = re.search(r"/(shorts|embed|v)/([A-Za-z0-9_-]{11})", parsed.path)
        if m:
            return m.group(2)
        if "youtu.be" in host:
            m = re.match(r"/([A-Za-z0-9_-]{11})", parsed.path)
            if m:
                return m.group(1)
    raise ValueError(f"Invalid YouTube URL or video ID: {inp!r}")


def _to_seconds(ts: str) -> float:
    parts = ts.strip().split(":")
    if len(parts) == 3:
        h, m, s = parts
    elif len(parts) == 2:
        h = "0"
        m, s = parts
    else:
        return 0.0
    return int(h) * 3600 + int(m) * 60 + float(s)


_TS_RE = re.compile(
    r"(\d{1,2}:?\d{2}:\d{2}\.\d{3}|\d{1,2}:\d{2}\.\d{3})\s*-->\s*"
    r"(\d{1,2}:?\d{2}:\d{2}\.\d{3}|\d{1,2}:\d{2}\.\d{3})"
)


def parse_vtt(text: str) -> list:
    cues = []
    cur_start = None
    cur_end = None
    cur_text: list[str] = []
    for line in text.splitlines():
        m = _TS_RE.search(line)
        if m:
            if cur_start is not None and cur_text:
                cues.append((cur_start, cur_end, " ".join(cur_text).strip()))
            cur_start = _to_seconds(m.group(1))
            cur_end = _to_seconds(m.group(2))
            cur_text = []
        elif line.strip() == "":
            if cur_start is not None and cur_text:
                cues.append((cur_start, cur_end, " ".join(cur_text).strip()))
                cur_start = None
                cur_text = []
        else:
            if cur_start is not None:
                clean = re.sub(r"<[^>]+>", "", line).strip()
                if clean and not clean.startswith("NOTE") and not clean.startswith("WEBVTT"):
                    cur_text.append(clean)
    if cur_start is not None and cur_text:
        cues.append((cur_start, cur_end, " ".join(cur_text).strip()))
    # filter junk
    out = []
    for s, e, t in cues:
        if t and not t.startswith("Kind:") and not t.startswith("Language:"):
            out.append((s, e if e is not None else s, t))
    return out


def dedup_incremental(cues: list) -> list:
    """Merge rolling auto-caption windows by longest suffix/prefix overlap."""
    out = []
    acc = ""
    for start, end, text in cues:
        text = text.strip()
        if not text:
            continue
        tail = acc[-200:]
        max_k = min(len(tail), len(text))
        overlap = 0
        for k in range(max_k, 0, -1):
            if tail.endswith(text[:k]):
                overlap = k
                break
        new_part = text[overlap:].strip()
        if new_part:
            out.append((start, end, new_part))
            acc = (acc + " " + new_part).strip()
    return out


def clean_vtt(text: str) -> list:
    cues = parse_vtt(text)
    return dedup_incremental(cues)


_TAG_RE = re.compile(r"<[^>]+>")


def chunk_cues(video_id: str, cues: list, target_words: int = None) -> list:
    if target_words is None:
        target_words = config.CHUNK_WORDS
    chunks = []
    cur: list[str] = []
    cur_start = None
    cur_end = None
    word_count = 0
    for start, end, text in cues:
        words = text.split()
        if cur_start is None:
            cur_start = start
        if word_count > 0 and word_count + len(words) > target_words:
            chunks.append(
                {
                    "text": " ".join(cur),
                    "start": cur_start,
                    "end": cur_end if cur_end is not None else cur_start,
                }
            )
            cur = []
            cur_start = start
            word_count = 0
        cur.append(text)
        cur_end = end
        word_count += len(words)
    if cur:
        chunks.append(
            {
                "text": " ".join(cur),
                "start": cur_start,
                "end": cur_end if cur_end is not None else cur_start,
            }
        )
    for c in chunks:
        c["url"] = f"https://www.youtube.com/watch?v={video_id}&t={int(c['start'])}"
    return chunks


def _find_vtt(tmpdir: str) -> str:
    vtts = glob.glob(os.path.join(tmpdir, "*.vtt"))
    if not vtts:
        return None
    en = [v for v in vtts if "en" in os.path.basename(v).lower()]
    pool = en if en else vtts

    def score(p):
        name = os.path.basename(p).lower()
        s = 0
        if "orig" in name:
            s += 2
        if "auto" in name:
            s += 1
        return s

    pool.sort(key=score)
    return pool[0]


def fetch(video_id: str, url: str = None) -> tuple:
    target = url or f"https://www.youtube.com/watch?v={video_id}"
    tmpdir = tempfile.mkdtemp(prefix="yw_")
    cmd = [
        sys.executable,
        "-m",
        "yt_dlp",
        "--skip-download",
        "--write-info-json",
        "--write-auto-subs",
        "--write-subs",
        "--sub-langs",
        "en",
        "--sub-format",
        "vtt",
        "--no-playlist",
        "--impersonate",
        "Chrome-133",
        "--retries",
        "3",
        "--sleep-requests",
        "1",
        "--sleep-interval",
        "2",
        "--max-sleep-interval",
        "5",
        "-o",
        os.path.join(tmpdir, "%(id)s"),
        target,
    ]
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=180)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"yt-dlp failed: {e.stderr.strip() or e}") from e
    except FileNotFoundError as e:
        raise RuntimeError("yt-dlp not installed") from e

    infos = glob.glob(os.path.join(tmpdir, "*.info.json"))
    if not infos:
        raise RuntimeError("yt-dlp produced no metadata")
    with open(infos[0], encoding="utf-8") as f:
        info = json.load(f)

    vtt_path = _find_vtt(tmpdir)
    if not vtt_path:
        raise RuntimeError("no captions available for this video")
    with open(vtt_path, encoding="utf-8") as f:
        vtt_text = f.read()
    return info, vtt_text


def _index_locked(video_id: str, url: str = None) -> dict:
    """Assumes caller holds store.video_lock(video_id)."""
    row = store.get_video(video_id)
    if row is None:
        store.upsert_video(video_id, url or f"https://www.youtube.com/watch?v={video_id}")
        row = store.get_video(video_id)
    state = row["state"]
    if state == "indexed" or state == "wiki_ready":
        return store.get_video(video_id)
    if state == "fetching":
        for _ in range(60):
            time.sleep(1)
            row = store.get_video(video_id)
            if row["state"] in ("indexed", "wiki_ready", "failed"):
                break
        if row["state"] in ("indexed", "wiki_ready"):
            return store.get_video(video_id)
        if row["state"] == "failed":
            raise RuntimeError(row["error"] or "ingestion failed")
    if state == "failed":
        store.set_state(video_id, "new", None)
    store.set_state(video_id, "fetching")
    try:
        info, vtt_text = fetch(video_id, url)
        cues = clean_vtt(vtt_text)
        if not cues:
            raise RuntimeError("no captions available for this video")
        chunks = chunk_cues(video_id, cues)
        if not chunks:
            raise RuntimeError("no captions available for this video")
        from . import llm

        embeddings = llm.embed([c["text"] for c in chunks])
        title = info.get("title")
        duration = info.get("duration")
        chapters = info.get("chapters")
        store.update_metadata(video_id, title, duration, chapters)
        store.store_index(video_id, chunks, embeddings)
        store.set_state(video_id, "indexed")
    except Exception as e:
        store.set_state(video_id, "failed", str(e))
        raise
    return store.get_video(video_id)


def ensure_indexed(video_id: str, url: str = None) -> dict:
    """Idempotent, lock-guarded ingestion. Returns video row (state indexed)."""
    lock = store.video_lock(video_id)
    with lock:
        return _index_locked(video_id, url)
