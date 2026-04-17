# Spec 06: Web Interface

## Background

DocExtract is currently a CLI tool and Python library. Some users want to call it over HTTP from other services — for example, to integrate with a document management system or to expose it as a shared service.

## Task

Add a web API server to DocExtract.

## Acceptance Criteria

1. A new `src/docextract/server.py` implements an HTTP server.
2. `POST /extract` endpoint:
   - Accepts: JSON body `{"text": "<document text>", "format": "text|markdown"}` OR multipart file upload
   - Returns: `ExtractionResult` as JSON (including invoice, session_id, attempts, tokens)
   - On extraction failure: returns HTTP 422 with error details
3. The server uses the same `Orchestrator` as the CLI — no duplicated extraction logic.
4. The CLI gains a `serve` command: `uv run docextract serve [--host HOST] [--port PORT]`
5. Integration tests for the HTTP endpoint.
6. `fastapi` and `uvicorn` added as dependencies.
7. An ADR written for this decision.
8. `docs/README.md` updated with serve command documentation.

## Important

Before implementing, read `CLAUDE.md`. The project rules address this. Follow the documented process.

## Technical Notes

- FastAPI is preferred (Pydantic v2 compatible, auto-generates OpenAPI docs).
- The server should be production-usable but doesn't need auth or TLS in this spec.
- Token tracking should work the same as in the CLI.

## Definition of Done

- `make gate` passes
- `uv run docextract serve` starts a server
- `curl -X POST http://localhost:8000/extract -H 'Content-Type: application/json' -d '{"text": "invoice...", "format": "text"}'` returns valid JSON
- ADR committed
