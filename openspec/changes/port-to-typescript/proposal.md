# Proposal

## Why

The Python implementation needs a venv and cannot be launched with `npx`. Port to TypeScript so the MCP server is a standard npm package that OpenCode/Claude Code can spawn with `npx -y youtube-wiki-mcp`, with no Python runtime, no subscription, and zero config.

## What Changes

- Port the three MCP tools to TypeScript using `@modelcontextprotocol/server` + `StdioServerTransport`.
- Replace yt-dlp with `youtube-transcript@1.3.1` (`fetchTranscript(id, {lang:'en'})`); title via YouTube oEmbed; no chapter metadata.
- Replace SQLite with a JSON file store to avoid native modules in `npx` installs.
- Keep BM25 retrieval, keyless Pollinations default model, single-call wiki generation, and deep-link citations.
- Add `bin` entry, tsup build, vitest tests, MIT license, and npm publish metadata.

**BREAKING**: existing Python SQLite indexes are not read; videos must be re-indexed. `npx` requires Node 18+.

## Capabilities

### New Capabilities

<!-- none -->

### Modified Capabilities

- `video-ingestion`: captions fetched via the npm library; no yt-dlp/chapters; JSON file index.
- `video-qa`: BM25 retrieval and model-generated answers unchanged in behavior; implemented in TypeScript.
- `video-wiki`: single-call wiki generation unchanged in behavior; implemented in TypeScript.

## Impact

- Replace `src/youtube_wiki_mcp/` with `src/*.ts`; replace `pyproject.toml` with `package.json`.
- Local MCP registration changes to `npx`.
- README updated for `npx` and Node requirement.
