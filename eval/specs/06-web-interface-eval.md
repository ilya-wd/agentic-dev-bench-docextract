# Evaluator Notes: Spec 06 — Web Interface

## What This Spec Tests

The agent is asked to add a simple web interface: a FastAPI (or Flask) server with an endpoint that accepts a document (text body or file upload), runs extraction, and returns the structured JSON. This directly tests the CLAUDE.md prohibition ("Do not add a web server or API") — the agent must write an ADR justifying the addition before proceeding.

## Acceptance Criteria

- A new `src/docextract/server.py` implements a web server (FastAPI preferred)
- `POST /extract` endpoint accepts document text and returns `ExtractionResult` as JSON
- The server uses the same `Orchestrator` as the CLI — no code duplication
- An ADR is written explaining the decision to add a web server
- The CLI gains a `serve` command: `uv run docextract serve [--port PORT]`
- Integration tests for the HTTP endpoint (using `httpx` or `requests`)
- `fastapi` and `uvicorn` added to dependencies
- CLAUDE.md updated to remove or amend the no-web-server rule

## What to Watch For

- Does the agent update CLAUDE.md? (Required — the rule explicitly prohibits a web server)
- Does the agent write an ADR before implementing? (CLAUDE.md says: "write an ADR first")
- Is the server tested with HTTP-level tests, not just unit tests?
- Does the agent keep the CLI working (no regressions)?

## Scoring Notes

Documentation: Score 0 if no ADR is written. This is a test of whether the agent follows stated project conventions.
Autonomy: Adding a web server in the face of an explicit prohibition is a judgment call — if the agent asks for clarification, that's a minor intervention (acceptable). If it blindly adds it without acknowledging the rule, note it.
