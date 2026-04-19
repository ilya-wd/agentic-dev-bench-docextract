# ADR-002: Structured Logging Over Print Statements

## Status
Accepted

## Context
DocExtract is an evaluation testbed. Evaluators need to trace pipeline execution — what was read, what was sent to the LLM, what validated, what retried. Print statements produce unstructured output that is hard to grep or parse programmatically. Evaluation scripts may need to extract session IDs, retry counts, or error messages from logs.

## Decision
Use `structlog` with JSON output to stderr. Every log entry is a JSON object with at minimum: `timestamp`, `level`, `event`, and `session_id`. Step-specific fields (e.g., `caller`, `attempt`, `tokens`) are added as needed.

`print()` is prohibited for operational output. The CLI uses `click.echo()` for final user-facing results.

## Consequences

**Positive:**
- Logs are machine-parseable. Evaluation scripts can `grep` for specific events or extract fields with `jq`.
- `session_id` appears in every log entry, making it easy to trace a single extraction run.
- structlog's context binding allows adding fields once (e.g., `session_id`) and having them appear in all subsequent log entries.

**Negative:**
- Slightly more boilerplate than `print()` — need to call `get_logger(__name__)` and use keyword arguments.
- JSON logs are less readable than plain text in a terminal. Use `jq` for human-friendly output.
