# Proposal

## Why

We want to ask questions about YouTube videos and get answers grounded in the transcript, with links to the exact moment. No existing tool does this locally with the user's own model subscription. Phase 1 delivers the foundation: a local MCP server that ingests a single video's captions into a searchable index and answers questions against it.

## What Changes

- Add a Python FastMCP server over stdio with one tool: `ask_wiki_question` (alias `ask_question`), taking a video URL/ID and a question.
- Add an ingestion pipeline: fetch captions + metadata via `yt-dlp`, clean auto-caption duplicates, chunk timed text, store in SQLite.
- Add embeddings via the OpenCode Go embeddings endpoint and retrieval (cosine similarity over stored vectors).
- Add RAG answer generation via the OpenCode Go chat completions endpoint, with `[t=…]` citations.
- Add a lazy index state machine (`new → fetching → indexed`) with idempotent, lock-guarded ingest.
- Validate input as a YouTube URL/ID before invoking `yt-dlp`.

## Capabilities

### New Capabilities
- `video-ingestion`: fetching, cleaning, chunking, storing, and indexing a single video's captions.
- `video-qa`: retrieving relevant chunks and answering questions with timestamp citations.

### Modified Capabilities
<!-- none -->

## Impact
- New package `youtube_wiki_mcp` (Python).
- New SQLite database under a configurable data dir.
- External: `yt-dlp`, OpenCode Go API (chat + embeddings), `httpx`, `numpy`.
- No existing code affected (greenfield).
