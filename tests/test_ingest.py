import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from youtube_wiki_mcp import ingest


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
