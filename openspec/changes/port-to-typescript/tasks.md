# Tasks

## 1. npm package scaffold

- [x] 1.1 Create package.json with name, bin, MIT license, scripts, deps (`@modelcontextprotocol/server`, `youtube-transcript`, `zod`), devDeps (tsup, vitest, typescript); verify `npm install`
- [x] 1.2 Add tsconfig and tsup config; verify `npm run build` emits dist/index.js with shebang

## 2. Ingestion

- [x] 2.1 Implement URL/ID normalization in `src/urls.ts`; verify watch/youtu.be/shorts/bare-ID tests
- [x] 2.2 Implement caption fetch via `youtube-transcript` with `lang:'en'` + oEmbed title; verify mocked fetch test
- [x] 2.3 Port dedup and chunking to `src/chunks.ts`; verify no rolling duplicates and deep links
- [x] 2.4 Implement JSON store + state machine + lock in `src/store.ts`; verify idempotent re-ingest

## 3. Retrieval and provider

- [x] 3.1 Implement BM25 in `src/retrieve.ts`; verify top-k tests
- [x] 3.2 Implement provider client in `src/provider.ts` with Pollinations default and config overrides; verify keyless call and 402/429 retry test

## 4. Tools

- [x] 4.1 Implement `ask_wiki_question` with lazy ingest, evidence, citations, usage; verify mocked end-to-end test
- [x] 4.2 Implement single-call wiki generation and `read_wiki_structure` / `read_wiki_contents`; verify TOC/pages/citations
- [x] 4.3 Register tools with Zod schemas and stdio transport in `src/index.ts`; verify list-tools shows exactly three tools (no alias)

## 5. Migration and docs

- [x] 5.1 Remove Python source and pyproject; verify repo contains only TS package
- [x] 5.2 Update README for `npx`, env vars, privacy note; update local `opencode.json` MCP command to `npx -y .` (published: `npx -y youtube-wiki-mcp`); verify tools call successfully
