import math

import numpy as np

from . import config
from . import ingest
from . import store


def retrieve(video_id: str, question: str, k: int = None) -> list:
    if k is None:
        k = config.TOP_K
    chunks = store.get_chunks(video_id)
    if not chunks:
        return []
    q_emb = ingest_embed(question)
    # cosine similarity
    mat = np.stack([c["embedding"] for c in chunks])
    q = np.asarray(q_emb, dtype=np.float32)
    # normalize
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
                "url": f"https://www.youtube.com/watch?v={video_id}&t={int(c['start'])}",
                "score": float(sims[int(i)]),
            }
        )
    return out


def ingest_embed(text: str) -> list[float]:
    from . import llm

    return llm.embed([text])[0]


def answer(video_id: str, question: str) -> dict:
    store_row = store.get_video(video_id)
    if store_row is None or store_row["state"] not in ("indexed", "wiki_ready", "wiki_generating"):
        # ensure indexed
        from . import ingest as ing

        ing.ensure_indexed(video_id)
    chunks = retrieve(video_id, question)
    if not chunks or max(c["score"] for c in chunks) < 0.15:
        # still try to answer? return no-relevant
        return {
            "answer": "I could not find relevant content in the transcript to answer this question.",
            "evidence": chunks,
            "usage": {},
        }
    context_lines = []
    for c in chunks:
        context_lines.append(f"[t={c['start']:.1f}] {c['text']}")
    context = "\n".join(context_lines)
    messages = [
        {
            "role": "system",
            "content": (
                "You answer questions about a YouTube video using only the provided "
                "transcript excerpts. Cite sources using [t=seconds] deep links "
                "(e.g. https://www.youtube.com/watch?v=ID&t=12). If the answer is not "
                "in the excerpts, say you cannot answer from the transcript."
            ),
        },
        {
            "role": "user",
            "content": f"Transcript excerpts:\n{context}\n\nQuestion: {question}",
        },
    ]
    from . import llm

    text, usage = llm.chat(messages)
    # build deep links in answer already from model; ensure evidence urls
    return {"answer": text, "evidence": chunks, "usage": usage}
