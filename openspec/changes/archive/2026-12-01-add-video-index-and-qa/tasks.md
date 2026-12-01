# Tasks

## 1. Project skeleton

- [x] 1.1 Create pyproject.toml with dependencies (mcp, httpx, numpy, yt-dlp) and a console script entry point; verify `pip install -e .` succeeds
- [x] 1.2 Create package layout `src/youtube_wiki_mcp/` with `__init__.py`, `server.py`, `ingest.py`, `store.py`, `llm.py`, `qa.py`; verify imports resolve

## 2. Ingestion pipeline

- [x] 2.1 Implement URL/ID validation and normalization in `ingest.py`; verify with unit tests for watch URLs, shorts, and bare IDs
- [x] 2.2 Implement yt-dlp invocation and VTT + metadata parsing; verify against a committed sample VTT fixture
- [x] 2.3 Implement auto-caption dedup cleaning; verify cleaned output has no rolling duplicates
- [x] 2.4 Implement timestamped chunking (~300 words); verify each chunk has start/end/deep link
- [x] 2.5 Implement SQLite schema and state machine (new/fetching/indexed/failed) with lock row; verify concurrent ingest test dedupes

## 3. Embeddings and retrieval

- [x] 3.1 Implement Go embeddings client in `llm.py`; verify a test embedding call returns a vector
- [x] 3.2 Store embeddings as BLOBs and implement cosine retrieval in `store.py`; verify top-k returns relevant chunks

## 4. Q&A tool

- [x] 4.1 Implement `ask_wiki_question` in `server.py` with lazy ingest then RAG answer; verify end-to-end on a real video
- [x] 4.2 Add citation formatting and evidence return; verify response includes `&t=` links and evidence chunks
- [x] 4.3 Add no-caption/unavailable error paths; verify clear errors on a no-caption video
- [x] 4.4 Add usage/cost metadata to response; verify Go allowance fields present

## 5. Tests and docs

- [x] 5.1 Add offline tests for URL validation, VTT cleaning, and chunking using committed fixtures; verify `pytest` passes
- [x] 5.2 Add README with env vars and MCP client config snippet; verify documented commands run as written
