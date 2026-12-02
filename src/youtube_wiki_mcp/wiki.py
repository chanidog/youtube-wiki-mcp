import json
import os
import re

import numpy as np

from . import config
from . import ingest
from . import llm
from . import store


def build_outline(video_id: str, chunks: list) -> str:
    lines = []
    for c in chunks:
        text = (c["text"] or "").strip()
        first = text.split(".")[0] if "." in text else text
        first = first[:120].strip()
        if not first:
            first = text[:120].strip()
        lines.append(f"[t={c['start']:.1f}] {first}")
    outline = "\n".join(lines)
    if len(outline) > 6000:
        # sample evenly
        step = max(1, len(lines) // 40)
        sampled = lines[::step]
        outline = "\n".join(sampled)
        if len(outline) > 6000:
            outline = outline[:6000]
    return outline


def _parse_toc(text: str) -> list:
    text = text.strip()
    if text.startswith("```"):
        # strip fence
        lines = text.splitlines()
        # remove first and last fence lines
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    try:
        toc = json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\[.*\]", text, re.S)
        if not m:
            return []
        try:
            toc = json.loads(m.group(0))
        except json.JSONDecodeError:
            return []
    out = []
    for s in toc:
        if not isinstance(s, dict):
            continue
        title = s.get("title")
        if not title:
            continue
        out.append(
            {
                "title": str(title),
                "purpose": str(s.get("purpose", "")),
                "parent": s.get("parent"),
            }
        )
    return out


def generate_toc(outline: str) -> list:
    messages = [
        {
            "role": "system",
            "content": (
                "You produce a JSON array of wiki sections for a YouTube video. "
                "Return only valid JSON, no markdown fences, no commentary."
            ),
        },
        {
            "role": "user",
            "content": (
                "Transcript outline (each line is [timestamp] first sentence):\n"
                f"{outline}\n\n"
                "Produce 4-8 sections as a JSON array. Each item: "
                '{"title": str, "purpose": str, "parent": null or parent title string}. '
                "Include a section titled 'Glossary' for key terms. "
                "Use canonical terminology from the transcript."
            ),
        },
    ]
    text, usage = llm.chat(messages)
    toc = _parse_toc(text)
    if not toc:
        toc = [
            {"title": "Overview", "purpose": "Overview of the video.", "parent": None},
            {"title": "Glossary", "purpose": "Key terms from the video.", "parent": None},
        ]
    if not any(s["title"].lower() == "glossary" for s in toc):
        toc.append({"title": "Glossary", "purpose": "Key terms from the video.", "parent": None})
    return toc


def _retrieve(video_id: str, query: str, chunks: list, k: int = 6) -> list:
    q_emb = llm.embed([query])[0]
    mat = np.stack([c["embedding"] for c in chunks])
    q = np.asarray(q_emb, dtype=np.float32)
    mat_n = mat / (np.linalg.norm(mat, axis=1, keepdims=True) + 1e-12)
    q_n = q / (np.linalg.norm(q) + 1e-12)
    sims = mat_n @ q_n
    order = np.argsort(sims)[::-1][:k]
    out = []
    for i in order:
        c = chunks[int(i)]
        out.append(
            {
                "text": c["text"],
                "start": c["start"],
                "end": c["end"],
            }
        )
    return out


def generate_page(video_id: str, section: dict, chunks: list) -> str:
    retrieved = _retrieve(video_id, f"{section['title']} {section['purpose']}", chunks)
    context = "\n".join(f"[t={c['start']:.1f}] {c['text']}" for c in retrieved)
    messages = [
        {
            "role": "system",
            "content": (
                "You write a Markdown wiki page for a YouTube video section. "
                "Use only the provided transcript excerpts. Cite claims with deep links "
                f"of the form https://www.youtube.com/watch?v={video_id}&t=seconds. "
                "Format: a short intro paragraph, then bullet points or subsections. "
                "End with a 'Sources' list of cited timestamps."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Video ID: {video_id}\n"
                f"Section: {section['title']}\n"
                f"Purpose: {section['purpose']}\n\n"
                f"Excerpts:\n{context}\n\n"
                "Write the page."
            ),
        },
    ]
    text, usage = llm.chat(messages)
    return text.strip().replace("watch?v=ID&", f"watch?v={video_id}&")


def ensure_wiki(video_id: str, url: str = None, refresh: bool = False,
                progress=None) -> list:
    """Returns the TOC list. Generates on demand. Assumes caller may not hold lock;
    acquires lock internally via store.video_lock."""
    lock = store.video_lock(video_id)
    with lock:
        row = store.get_video(video_id)
        if row is None:
            ingest._index_locked(video_id, url)
            row = store.get_video(video_id)
        if row is None or row.get("state") not in ("indexed", "wiki_ready", "wiki_generating"):
            ingest._index_locked(video_id, url)
            row = store.get_video(video_id)
        if row.get("state") == "failed":
            raise RuntimeError(row.get("error") or "ingestion failed")
        if store.has_wiki(video_id) and not refresh:
            return store.get_wiki_toc(video_id)
        # generate
        store.set_state(video_id, "wiki_generating")
        try:
            chunks = store.get_chunks(video_id)
            if not chunks:
                raise RuntimeError("no chunks available")
            outline = build_outline(video_id, chunks)
            if progress:
                progress("Generating table of contents...")
            toc = generate_toc(outline)
            if progress:
                progress(f"Generating {len(toc)} pages...")
            pages = []
            for i, sec in enumerate(toc):
                if progress:
                    progress(f"Generating page {i + 1}/{len(toc)}: {sec['title']}")
                content = generate_page(video_id, sec, chunks)
                pages.append(
                    {"title": sec["title"], "parent": sec.get("parent"), "content": content}
                )
            store.set_wiki_toc(video_id, toc)
            store.store_wiki_pages(video_id, pages)
            store.set_state(video_id, "wiki_ready")
        except Exception as e:
            store.set_state(video_id, "failed", str(e))
            raise
        return store.get_wiki_toc(video_id)