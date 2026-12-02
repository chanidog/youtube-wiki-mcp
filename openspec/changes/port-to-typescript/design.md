# Design

## Context

Port the local MCP server from Python to TypeScript for `npx` distribution. Specs define modified behavior for `video-ingestion`, `video-qa`, `video-wiki`; other requirements unchanged.

## Goals / Non-Goals

**Goals:**

- `npx -y youtube-wiki-mcp` launches the server with no Python, venv, or subscription.
- Exactly three tools (`ask_wiki_question`, `read_wiki_structure`, `read_wiki_contents`); no legacy alias.
- Keyless Pollinations default model; BM25 retrieval; single-call wiki.
- Node 18+, MIT, zero native dependencies.

**Non-Goals:**

- Native Anthropic/Gemini adapters.
- Web hosting/auth.
- Reading legacy Python SQLite indexes.

## Decisions

- **MCP SDK**: `@modelcontextprotocol/server`, `StdioServerTransport` from `@modelcontextprotocol/server/stdio`, Zod v4 schemas in `registerTool`. Use `serveStdio` for the 2026 protocol era when available.
- **Captions**: `youtube-transcript@1.3.1` with `{lang:'en'}`; segments have `offset`/`duration` in ms and line breaks to normalize. Its error strings are unreliable for missing videos, so normalize to our own errors.
- **Title**: YouTube oEmbed GET, no key; optional.
- **Dedup/chunk**: port the suffix-prefix overlap merge and ~300-word chunking to TS.
- **Store**: single JSON file `~/.local/share/youtube-wiki-mcp/index.json` with videos, chunks, toc, pages, state. Atomic writes via temp file + rename. In-process lock map for concurrent dedup.
- **Retrieval**: pure TS BM25 (tokenize, IDF, TF saturation). Embeddings optional via provider `/embeddings`.
- **Provider**: `fetch` to `https://text.pollinations.ai/openai`, model `openai-fast`; config overrides `YOUTUBE_WIKI_LLM_BASE_URL`, `YOUTUBE_WIKI_LLM_KEY`, `YOUTUBE_WIKI_LLM_MODEL`, `YOUTUBE_WIKI_RETRIEVAL`. Handle 402/429 `Retry-After`; serialize calls; respect 16k prompt/800–1500 token reply caps.
- **Wiki**: one model call returning JSON `{toc, pages}`; enrich locally with retrieved chunks and deep links.
- **Packaging**: `tsup` build to `dist/index.js`, `bin` entry, `files: ["dist","README.md"]`, vitest tests, npm publish.

Alternatives: keep Python + npm wrapper (rejected — still needs Python); SQLite via better-sqlite3 (rejected — native build); hosted transcript API (rejected — local npx uses residential IP).

## Risks / Trade-offs

- [youtube-transcript uses unofficial endpoints] → pin version, clear errors, document fragility.
- [Public model best-effort] → retry/backoff, configurable private endpoint.
- [JSON file concurrency] → single-process lock; acceptable for local tool.

## Migration Plan

N/A for code; users re-index videos after upgrading. Existing Python SQLite DB is ignored.

## Open Questions

None.
