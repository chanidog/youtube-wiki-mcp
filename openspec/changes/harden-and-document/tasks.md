# Tasks

## 1. Concurrency and failure states

- [x] 1.1 Add lock row and state checks; verify concurrent ingest test dedupes
- [x] 1.2 Add explicit `failed` state with stored error; verify failed video reports clear error

## 2. Resilience

- [x] 2.1 Add timeouts and retries around Go API calls; verify retry on transient failure
- [x] 2.2 Surface Go usage/cost in responses; verify fields present

## 3. Documentation

- [x] 3.1 Write README with env vars and MCP client config; verify documented commands run
- [x] 3.2 Add examples for ask and read flows; verify examples succeed
