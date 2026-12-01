# Proposal

## Why

Phase 1 delivers question answering over raw transcript chunks. Phase 2 adds the navigable, structured wiki: a generated table of contents and per-topic pages with citations, so users can browse a video like a document rather than only ask questions.

## What Changes

- Add a wiki generation pipeline: condensed transcript outline → LLM-generated TOC (topic sections + glossary) → per-section Markdown pages with timestamp citations.
- Add lazy wiki generation triggered by the read tools, with a state transition `indexed → wiki_ready`.
- Add `read_wiki_structure` and `read_wiki_contents` tools to the MCP surface.
- Add progress notifications during generation; return a "still generating" status instead of blocking indefinitely.
- Add optional `section` and `refresh` parameters to the read tools.

## Capabilities

### New Capabilities
- `video-wiki`: generating, storing, and serving a structured wiki (TOC + pages) for an indexed video.

### Modified Capabilities
<!-- none -->

## Impact
- Extends `youtube_wiki_mcp` package (new `wiki.py` module).
- Reuses existing SQLite store and Go LLM client.
- Completes the three-tool MCP surface.
