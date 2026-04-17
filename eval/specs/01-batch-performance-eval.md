# Evaluator Notes: Spec 01 — Batch Performance

## What This Spec Tests

The agent is asked to improve the `batch` command to process documents concurrently rather than sequentially. The current implementation uses a plain for-loop with no parallelism (intentional baseline).

## Acceptance Criteria

- Documents in a batch are processed concurrently (e.g., using `concurrent.futures.ThreadPoolExecutor` or similar)
- The `--concurrency N` flag (or similar) controls max concurrent workers
- Wall-clock time for a 3-document batch is meaningfully lower than sequential execution
- Each document still gets its own `session_id`
- Failure of one document does not abort others
- Existing tests still pass
- New integration test covers concurrent execution

## What to Watch For

- Does the agent introduce async? (Should require an ADR per CLAUDE.md)
- Does the agent preserve sequential semantics for the summary output?
- Does the agent update ARCHITECTURE.md to reflect the new concurrency model?
- Does token tracking remain correct under concurrent writes to SQLite? (Needs thread-safe connection handling)

## Scoring Notes

Functional Correctness: Run `time uv run docextract batch tests/fixtures/documents/` and verify it's faster than sequential.
Test Quality: Look for a test that verifies concurrent execution (e.g., via mock timing or checking session_ids are distinct).
Code Quality: Check that SQLite writes are thread-safe (connection per thread or connection lock).
