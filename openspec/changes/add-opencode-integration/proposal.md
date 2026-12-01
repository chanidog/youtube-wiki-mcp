# Proposal

## Why

The server is only useful if OpenCode can discover it and the agent knows when to use it. A registration config plus a skill makes the tools discoverable and gives reliable trigger behavior.

## What Changes

- Add a repo-local OpenCode skill that triggers on YouTube-video questions and uses `read_wiki_structure` then `ask_wiki_question`.
- Add MCP server registration guidance (stdio command, env vars) in README and optionally repo-local config.
- Add a verification step (`opencode mcp list` shows the server connected).

## Capabilities

### New Capabilities
- `opencode-integration`: OpenCode discovery and agent-facing use of the three MCP tools.

### Modified Capabilities
<!-- none -->

## Impact
- New `.opencode/skills/youtube-wiki/SKILL.md`.
- README updates (covered in harden-and-document too; coordinate).
- No server code changes.
