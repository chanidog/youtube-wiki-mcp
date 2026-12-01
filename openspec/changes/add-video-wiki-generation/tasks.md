# Tasks

## 1. Wiki generation core

- [x] 1.1 Implement condensed transcript outline builder; verify outline fits in model context for a long video
- [x] 1.2 Implement TOC generation LLM call with glossary; verify TOC has sections and glossary
- [x] 1.3 Implement per-section page generation with chunk retrieval; verify pages contain citations
- [x] 1.4 Persist wiki pages in SQLite; verify re-read returns stored pages

## 2. MCP read tools

- [x] 2.1 Register `read_wiki_structure` with lazy generation; verify TOC returned
- [x] 2.2 Register `read_wiki_contents` with optional section/refresh; verify single section returns one page
- [x] 2.3 Emit progress notifications during generation; verify status returned if not complete

## 3. Tests and docs

- [x] 3.1 Add tests for TOC/page generation using a mocked LLM; verify citation presence
- [x] 3.2 Update README with read tool usage; verify documented examples run
