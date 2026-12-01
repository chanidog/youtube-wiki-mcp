import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from unittest.mock import patch, MagicMock

from youtube_wiki_mcp import config, llm


def test_chat_retries_on_500(monkeypatch):
    monkeypatch.setattr(config, "GO_KEY", "test-key")
    responses = [
        MagicMock(status_code=500, text="boom", json=lambda: {}),
        MagicMock(status_code=200, text="ok", json=lambda: {"choices": [{"message": {"content": "hi"}}], "usage": {}}),
    ]
    calls = {"n": 0}

    def fake_post(url, **kwargs):
        r = responses[calls["n"]]
        calls["n"] += 1
        return r

    with patch("youtube_wiki_mcp.llm.httpx.post", side_effect=fake_post), \
         patch("youtube_wiki_mcp.llm.time.sleep", return_value=None):
        text, usage = llm.chat([{"role": "user", "content": "hi"}])
    assert text == "hi"
    assert calls["n"] == 2