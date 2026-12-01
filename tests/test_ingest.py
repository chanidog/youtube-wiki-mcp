import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from youtube_wiki_mcp import ingest

import threading
import pytest


def test_failed_state_on_no_captions(monkeypatch):
    import youtube_wiki_mcp.ingest as ing
    import youtube_wiki_mcp.store as st
    st.init_db()
    vid = "nocaps1"
    st.upsert_video(vid, f"https://www.youtube.com/watch?v={vid}")
    # make fetch raise "no captions"
    def boom(v, u=None):
        raise RuntimeError("no captions available for this video")
    monkeypatch.setattr(ing, "fetch", boom)
    try:
        ing.ensure_indexed(vid)
    except RuntimeError:
        pass
    row = st.get_video(vid)
    assert row["state"] == "failed"
    assert "no captions" in (row["error"] or "")


def test_concurrent_ingest_dedupes(monkeypatch):
    import time
    import threading
    from unittest.mock import patch
    import youtube_wiki_mcp.ingest as ing
    import youtube_wiki_mcp.store as st
    st.init_db()
    vid = "concur3"
    st.delete_video(vid)
    st.upsert_video(vid, f"https://www.youtube.com/watch?v={vid}")
    calls = {"n": 0}

    def slow_fetch(v, u=None):
        calls["n"] += 1
        time.sleep(0.3)
        return {"title": "t"}, "00:00:00.000 --> 00:00:02.000\nhello world"

    monkeypatch.setattr(ing, "fetch", slow_fetch)
    with patch("youtube_wiki_mcp.llm.embed", return_value=[[0.1, 0.2, 0.3, 0.4]]):
        def worker():
            ing.ensure_indexed(vid)
        ts = [threading.Thread(target=worker) for _ in range(2)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
    assert calls["n"] == 1
    row = st.get_video(vid)
    assert row["state"] == "indexed"


def test_normalize_bare_id():
    assert ingest.normalize_video_id("dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_normalize_watch_url():
    assert ingest.normalize_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_normalize_shorts():
    assert ingest.normalize_video_id("https://www.youtube.com/shorts/dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_normalize_youtu_be():
    assert ingest.normalize_video_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_normalize_invalid():
    try:
        ingest.normalize_video_id("https://example.com/foo")
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_clean_vtt_dedups():
    with open(os.path.join(os.path.dirname(__file__), "fixtures", "sample.vtt")) as f:
        text = f.read()
    cues = ingest.clean_vtt(text)
    joined = " ".join(t for _, _, t in cues)
    # should not contain rolling duplicate "Hello there" twice as separate? incremental words
    assert "Hello" in joined
    assert "thanks" in joined


def test_chunk_cues():
    cues = [(0.0, 2.0, "hello world"), (2.0, 4.0, "foo bar baz")]
    chunks = ingest.chunk_cues("dQw4w9WgXcQ", cues, target_words=2)
    assert len(chunks) >= 1
    for c in chunks:
        assert "start" in c and "end" in c and "url" in c
        assert "t=" in c["url"]
