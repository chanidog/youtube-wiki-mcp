# Design

## Context

Extends Phase 1's store and LLM client. See proposal.md - Why. Specs define `video-wiki` behavior.

## Goals / Non-Goals

**Goals:**
- Two-phase generation (TOC then pages) with progress.
- State transition `indexed → wiki_ready`.
- Optional section/refresh filters.

**Non-Goals:**
- Re-implementing ingestion (reuse Phase 1).
- No-caption fallback or vision.

## Decisions

- **Condensed outline first**: build a per-chunk one-line summary (first sentence or LLM-summarized) to keep TOC call within context; then fan out per section.
- **Fan-out page generation**: one LLM call per TOC section, retrieving relevant chunks per section.
- **Always include a glossary section** (DeepWiki precedent).
- **Progress via MCP notifications**; if generation exceeds a cap, return status instead of blocking.
- **Store wiki as Markdown pages in SQLite** keyed by video ID + section title.

## Risks / Trade-offs

- [TOC quality] → iterate prompt; keep section count capped (~8).
- [Page generation cost] → use cheap model, limit sections.
- [Long videos] → sample/condense chunks for outline.

## Migration Plan

N/A.

## Open Questions

- Whether to generate per-chunk summaries with LLM or heuristic (first sentence) — decide during implementation.
