# youtube-wiki-mcp

Local MCP server (stdio) that ingests a single YouTube video's captions and answers questions with timestamp citations.

## Install

```bash
uv venv --python 3.14 .venv
uv pip install -e ".[dev]"
```

Requires `yt-dlp` on PATH (the venv's is fine) and Python 3.10+.

## Configuration

Environment variables (all optional except the API key, which is auto-loaded from OpenCode's credential store if present):

| Var | Default | Meaning |
|---|---|---|
| `OPENCODE_API_KEY` | (from OpenCode DB) | Console personal API key |
| `OPENCODE_INFERENCE_BASE` | `https://opencode.ai/inference/go/openai/v1` | Go inference base URL |
| `YOUTUBE_WIKI_MODEL` | `hy4-flash` | Chat model |
| `YOUTUBE_WIKI_EMBED_MODEL` | `text-embedding-3-small` | Embedding model |
| `YOUTUBE_WIKI_DATA_DIR` | `~/.local/share/youtube-wiki-mcp` | SQLite DB location |
| `YOUTUBE_WIKI_TOP_K` | `8` | Chunks retrieved per question |
| `YOUTUBE_WIKI_CHUNK_WORDS` | `300` | Target chunk size |
| `YOUTUBE_WIKI_REASONING_EFFORT` | `none` | Reasoning effort for chat models |

## OpenCode MCP config

```json
{
  "mcp": {
    "youtube-wiki": {
      "type": "local",
      "command": ["/path/to/.venv/bin/youtube-wiki-mcp"],
      "environment": {
        "OPENCODE_API_KEY": "{env:OPENCODE_API_KEY}"
      }
    }
  }
}
```

Or via CLI: `opencode mcp add youtube-wiki --command /path/to/.venv/bin/youtube-wiki-mcp`

## Tools

- `ask_wiki_question(video_url_or_id, question)` — answer grounded in the transcript, with `&t=` links and evidence chunks.
- `read_wiki_structure(video_url_or_id, refresh=False)` — generated table of contents (with glossary).
- `read_wiki_contents(video_url_or_id, section=None, refresh=False)` — generated wiki pages, optionally a single section.
- `ask_question(...)` — alias for `ask_wiki_question`.

## Usage

Ask about any public YouTube video with captions:

> Using youtube-wiki, what is https://www.youtube.com/watch?v=dQw4w9WgXcQ about?

Browse the generated wiki:

> Read the wiki structure for https://www.youtube.com/watch?v=dQw4w9WgXcQ, then show the "Glossary" page.

## Tests

```bash
.venv/bin/python -m pytest -q
```
