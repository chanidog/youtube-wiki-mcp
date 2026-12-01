import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from unittest.mock import patch

from youtube_wiki_mcp import store, wiki


def _setup_video(vid):
    store.init_db()
    # ensure video row exists
    store.upsert_video(vid, f"https://www.youtube.com/watch?v={vid}")
    store.set_state(vid, "indexed")
    # insert a couple of chunks with fake embeddings
    import numpy as np
    chunks = [
        {"text": "Hello world. This is a test.", "start": 0.0, "end": 2.0},
        {"text": "Another chunk here.", "start": 2.0, "end": 4.0},
    ]
    embs = [[0.1] * 4, [0.2] * 4]
    store.store_index(vid, chunks, embs)


def test_build_outline():
    chunks = [{"text": "Hello world. More.", "start": 1.0, "end": 2.0}]
    out = wiki.build_outline("v", chunks)
    assert "[t=1.0]" in out
    assert "Hello world" in out


def test_generate_toc_parses_json():
    toc_json = json.dumps([
        {"title": "Intro", "purpose": "intro", "parent": None},
        {"title": "Glossary", "purpose": "terms", "parent": None},
    ])
    with patch("youtube_wiki_mcp.wiki.llm.chat", return_value=(toc_json, {})):
        toc = wiki.generate_toc("outline")
    assert len(toc) == 2
    assert toc[0]["title"] == "Intro"


def test_ensure_wiki_creates_pages():
    vid = "testwiki1"
    _setup_video(vid)
    toc_json = json.dumps([
        {"title": "Intro", "purpose": "intro", "parent": None},
        {"title": "Glossary", "purpose": "terms", "parent": None},
    ])
    page_text = "A page with [t=0.0](https://www.youtube.com/watch?v=x&t=0)."
    with patch("youtube_wiki_mcp.wiki.llm.chat", side_effect=[(toc_json, {}), (page_text, {}), (page_text, {})]), \
         patch("youtube_wiki_mcp.wiki.llm.embed", return_value=[[0.1, 0.2, 0.3, 0.4]]):
        toc = wiki.ensure_wiki(vid, refresh=True)
    assert len(toc) == 2
    pages = store.get_wiki_pages(vid)
    assert len(pages) == 2
    assert "t=" in pages[0]["content"] or "t=" in pages[1]["content"]


def test_read_wiki_contents_section_filter():
    vid = "testwiki2"
    _setup_video(vid)
    toc_json = json.dumps([{"title": "Intro", "purpose": "intro", "parent": None}, {"title": "Glossary", "purpose": "terms", "parent": None}])
    page_text = "content"
    with patch("youtube_wiki_mcp.wiki.llm.chat", side_effect=[(toc_json, {}), (page_text, {}), (page_text, {})]), \
         patch("youtube_wiki_mcp.wiki.llm.embed", return_value=[[0.1, 0.2, 0.3, 0.4]]), \
         patch("youtube_wiki_mcp.ingest.normalize_video_id", return_value=vid):
        wiki.ensure_wiki(vid, refresh=True)
    from youtube_wiki_mcp import server
    with patch("youtube_wiki_mcp.ingest.normalize_video_id", return_value=vid):
        res = server.read_wiki_contents(vid, section="Intro")
    assert len(res["pages"]) == 1
    assert res["pages"][0]["title"] == "Intro"
    with patch("youtube_wiki_mcp.ingest.normalize_video_id", return_value=vid):
        res2 = server.read_wiki_contents(vid, section="nope")
    assert len(res2["pages"]) == 0