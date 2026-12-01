# Design

## Context

Greenfield Python package. No existing code. See proposal.md - Why. Specs define observable behavior for `video-ingestion` and `video-qa`.

## Goals / Non-Goals

**Goals:**
- A runnable stdio MCP server with `ask_wiki_question`.
- Idempotent, lock-guarded ingestion keyed by video ID.
- Clean separation: ingest module, store module, LLM client, QA module.

**Non-Goals:**
- Wiki page generation (Phase 2).
- No-caption fallback or vision (out of scope).
- Web UI or hosted mode.

## Decisions

- **FastMCP over stdio** — matches OpenCode/Claude Code MCP config; no HTTP server to run.
- **SQLite + numpy cosine** over a vector DB — single-video scale (hundreds of chunks), zero infra.
- **yt-dlp for captions+metadata** — one tool gives title, chapters, duration, and VTT; works locally without cloud IP blocks.
- **OpenCode Go for both chat and embeddings** — one API key; `httpx` client, no provider SDK.
- **State machine in SQLite** (`new/fetching/indexed/failed`) with a lock row — prevents concurrent duplicate fetches.
- **Raw-chunk RAG for answers** rather than generated wiki — faster and better grounded in primary source.
- **VTT cleaning** dedupes rolling auto-caption cues by detecting prefix/suffix overlap between consecutive cues.

Alternatives considered: `youtube-transcript-api` (rejected — blocked on cloud IPs, no metadata); sentence-transformers (rejected — heavier install, keeps Go allowance for generation); vector DB (rejected — overkill for single video).

## Risks / Trade-offs

- [yt-dlp breaks on YouTube changes] → pin version, wrap in try/except, clear error.
- [Auto-caption noise] → aggressive dedup; store raw + cleaned for debugging.
- [Go chat latency] → cap retrieved chunks, use cheap model, short timeout.
- [Concurrent ingest race] → SQLite lock row + state check before fetch.

## Migration Plan

N/A — greenfield.

## Open Questions

- Exact chunk size tuning (start 300 words, adjust after testing).
