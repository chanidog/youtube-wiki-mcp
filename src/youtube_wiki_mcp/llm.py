import os
import sqlite3
import time
import uuid

import httpx

from . import config


def _session_id() -> str:
    global _sid
    try:
        _sid
    except NameError:
        _sid = str(uuid.uuid4())
    return _sid


_sid = None


def _headers() -> dict:
    global _sid
    if _sid is None:
        _sid = str(uuid.uuid4())
    h = {
        "Authorization": f"Bearer {config.GO_KEY}",
        "Content-Type": "application/json",
        "User-Agent": config.USER_AGENT,
        "x-opencode-session": _sid,
    }
    return h


def _request_with_retry(method, url, **kwargs):
    last_exc = None
    for attempt in range(3):
        try:
            resp = method(url, **kwargs)
            if resp.status_code < 500 and resp.status_code != 429:
                return resp
            last_exc = RuntimeError(f"HTTP {resp.status_code}: {resp.text[:200]}")
        except (httpx.TimeoutException, httpx.ConnectError, httpx.ReadError) as e:
            last_exc = e
        if attempt < 2:
            time.sleep(2 ** attempt)
    if last_exc is not None:
        raise last_exc
    return resp


def embed(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    if not config.GO_KEY:
        raise RuntimeError("OPENCODE_API_KEY is not set")
    url = f"{config.GO_BASE}/embeddings"
    out: list[list[float]] = []
    bs = 64
    for i in range(0, len(texts), bs):
        batch = texts[i : i + bs]
        resp = _request_with_retry(
            httpx.post,
            url,
            headers=_headers(),
            json={"model": config.EMBED_MODEL, "input": batch},
            timeout=120,
        )
        if resp.status_code != 200:
            raise RuntimeError(f"embeddings failed: {resp.status_code} {resp.text}")
        data = resp.json()["data"]
        for d in data:
            out.append(d["embedding"])
    return out


def chat(messages: list[dict], model: str = None, reasoning_effort: str = None) -> tuple[str, dict]:
    if not config.GO_KEY:
        raise RuntimeError("OPENCODE_API_KEY is not set")
    model = model or config.MODEL
    url = f"{config.GO_BASE}/chat/completions"
    if reasoning_effort is None:
        reasoning_effort = os.environ.get("YOUTUBE_WIKI_REASONING_EFFORT", "none")
    payload = {"model": model, "messages": messages}
    if reasoning_effort:
        payload["reasoning_effort"] = reasoning_effort
    resp = _request_with_retry(
        httpx.post,
        url,
        headers=_headers(),
        json=payload,
        timeout=120,
    )
    if resp.status_code == 400 and "reasoning_effort" in resp.text.lower():
        payload.pop("reasoning_effort", None)
        resp = _request_with_retry(
            httpx.post,
            url,
            headers=_headers(),
            json=payload,
            timeout=120,
        )
    if resp.status_code != 200:
        raise RuntimeError(f"chat failed: {resp.status_code} {resp.text}")
    j = resp.json()
    content = j["choices"][0]["message"].get("content") or ""
    usage = j.get("usage", {})
    return content, usage
