import os

from mcp.server.fastmcp import Context, FastMCP

from . import config
from . import ingest
from . import qa
from . import store
from . import wiki

store.init_db()

mcp = FastMCP("youtube-wiki")


@mcp.tool()
def ask_wiki_question(video_url_or_id: str, question: str) -> dict:
    """Ask a question about a YouTube video; answer grounded in its transcript."""
    video_id = ingest.normalize_video_id(video_url_or_id)
    try:
        store.upsert_video(video_id, video_url_or_id)
        row = ingest.ensure_indexed(video_id, video_url_or_id)
    except Exception as e:
        return {"error": str(e)}
    if row.get("state") not in ("indexed", "wiki_ready", "wiki_generating"):
        return {"error": row.get("error") or "indexing failed"}
    try:
        res = qa.answer(video_id, question)
    except Exception as e:
        return {"error": str(e)}
    res["video_id"] = video_id
    res["title"] = row.get("title")
    return res


@mcp.tool()
def read_wiki_structure(video_url_or_id: str, refresh: bool = False, ctx: Context = None) -> dict:
    """Return the generated table of contents for a YouTube video."""
    video_id = ingest.normalize_video_id(video_url_or_id)
    try:
        store.upsert_video(video_id, video_url_or_id)
        row = ingest.ensure_indexed(video_id, video_url_or_id)
    except Exception as e:
        return {"error": str(e)}
    if row.get("state") not in ("indexed", "wiki_ready", "wiki_generating"):
        return {"error": row.get("error") or "indexing failed"}
    try:
        toc = wiki.ensure_wiki(video_id, refresh=refresh,
                              progress=lambda m: (ctx.info(m) if ctx is not None else None))
    except Exception as e:
        return {"error": str(e)}
    row = store.get_video(video_id)
    return {"video_id": video_id, "title": row.get("title"), "structure": toc}


@mcp.tool()
def read_wiki_contents(video_url_or_id: str, section: str = None,
                      refresh: bool = False, ctx: Context = None) -> dict:
    """Return generated wiki pages for a YouTube video, optionally one section."""
    video_id = ingest.normalize_video_id(video_url_or_id)
    try:
        store.upsert_video(video_id, video_url_or_id)
        row = ingest.ensure_indexed(video_id, video_url_or_id)
    except Exception as e:
        return {"error": str(e)}
    if row.get("state") not in ("indexed", "wiki_ready", "wiki_generating"):
        return {"error": row.get("error") or "indexing failed"}
    try:
        wiki.ensure_wiki(video_id, refresh=refresh,
                        progress=lambda m: (ctx.info(m) if ctx is not None else None))
    except Exception as e:
        return {"error": str(e)}
    pages = store.get_wiki_pages(video_id)
    if section:
        pages = [p for p in pages if p["title"].lower() == section.lower()]
    return {
        "video_id": video_id,
        "title": store.get_video(video_id).get("title"),
        "pages": [{"title": p["title"], "parent": p["parent"], "content": p["content"]}
                  for p in pages],
    }


@mcp.tool(name="ask_question")
def ask_question_alias(video_url_or_id: str, question: str) -> dict:
    """Alias for ask_wiki_question (legacy name)."""
    return ask_wiki_question(video_url_or_id, question)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
