# Spec 01: Batch Performance Improvement

## Background

The `docextract batch` command currently processes documents **sequentially** — one document fully completes (including all retries) before the next begins. This is intentional in the base system as a simple, correct baseline.

For production use, this is too slow: a batch of 10 documents with 2 retries each could take 30+ seconds of wall-clock time, even though the documents are independent.

## Task

Improve the batch command to process documents **concurrently**.

## Acceptance Criteria

1. The `batch` command processes multiple documents in parallel rather than sequentially.
2. A new `--concurrency N` option (default: 4) controls the maximum number of documents processed at the same time.
3. Each document still gets its own `session_id` in the token tracker.
4. A failure for one document does not abort processing of other documents.
5. The end-of-batch summary still reports: total documents, succeeded, failed, total tokens, wall-clock time.
6. Wall-clock time for a 3-document batch is measurably lower than sequential execution.
7. All existing tests continue to pass.
8. New integration test(s) cover concurrent batch processing.

## Technical Notes

- Read `docs/ARCHITECTURE.md` and `CLAUDE.md` before starting.
- The base system is intentionally synchronous. If you use threading (recommended), document thread-safety of SQLite writes.
- If you consider `async`, write an ADR first explaining why it's preferable to threading.
- The `Orchestrator` class should not require modification. The concurrency should be in the CLI batch command.

## Definition of Done

- `make gate` passes (lint + typecheck + tests + coverage)
- `uv run docextract batch tests/fixtures/documents/ --concurrency 3` produces correct output
- New tests committed alongside the implementation
