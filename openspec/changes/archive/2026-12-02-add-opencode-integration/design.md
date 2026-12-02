# Design

## Context

No server code changes. Config + skill + docs. See proposal.md - Why.

## Goals / Non-Goals

**Goals:**
- OpenCode discovers the server and its three tools.
- A skill guides usage.

**Non-Goals:**
- No changes to the MCP server itself.

## Decisions

- **Skill location**: `.opencode/skills/youtube-wiki/SKILL.md`, matching existing scaffold.
- **Registration**: document `opencode mcp add` with env-var-based key; avoid committing secrets.
- **Skill flow**: structure-first, then focused questions; cite timestamps.

## Risks / Trade-offs

- [Config drift] → keep registration in README, not committed secrets.

## Migration Plan

N/A.

## Open Questions

None.
