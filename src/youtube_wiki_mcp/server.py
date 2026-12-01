import os

from mcp.server.fastmcp import FastMCP

from . import config
from . import ingest
from . import qa
from . import store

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
    if row.get("state") != "indexed":
        return {"error": row.get("error") or "indexing failed"}
    try:
        res = qa.answer(video_id, question)
    except Exception as e:
        return {"error": str(e)}
    res["video_id"] = video_id
    res["title"] = row.get("title")
    return res


@mcp.tool(name="ask_question")
def ask_question_alias(video_url_or_id: str, question: str) -> dict:
    """Alias for ask_wiki_question (legacy name)."""
    return ask_wiki_question(video_url_or_id, question)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
