# Proposal

## Why

Phases 1 and 2 deliver the functional server. Phase 3 makes it robust for real use: concurrent calls, clear failure states, refresh, progress, and documentation so a user can install and run it.

## What Changes

- Add lock-guarded idempotency and explicit `failed` states for ingest/generation.
- Add clear errors for no-caption, private, deleted, and invalid videos.
- Add `refresh` semantics and progress notifications.
- Add Go usage/cost reporting and basic timeouts/retries.
- Add README with env vars, MCP client config, and examples.

## Capabilities

### New Capabilities
<!-- none -->

### Modified Capabilities
<!-- none - no spec-level behavior changes; hardening of existing capabilities -->

## Impact
- No new capabilities; hardening of `video-ingestion`, `video-qa`, `video-wiki`.
- Documentation and tests only for behavior already specified.
