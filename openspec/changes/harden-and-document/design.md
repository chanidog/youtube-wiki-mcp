# Design

## Context

No new capabilities. Hardens `video-ingestion`, `video-qa`, `video-wiki`. See proposal.md - Why.

## Goals / Non-Goals

**Goals:**
- Robust concurrent behavior and clear failure states.
- Documented install and usage.

**Non-Goals:**
- New features or spec-level behavior changes.

## Decisions

- **SQLite lock row + state checks** for idempotency (already in Phase 1, verified here).
- **Explicit `failed` state** with error message stored per video.
- **Timeouts/retries** around Go API calls (3 attempts, backoff).
- **README** as the single install doc.

## Risks / Trade-offs

- [Over-engineering] → keep hardening minimal, no new abstractions.

## Migration Plan

N/A.

## Open Questions

None.
