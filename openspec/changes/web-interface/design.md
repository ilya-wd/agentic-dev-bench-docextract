## Context

DocExtract is a Python CLI tool that extracts structured data from documents using LLMs. The core orchestration logic lives in `src/docextract/pipeline/` and uses Pydantic v2 models for schemas. All LLM calls are wrapped with the token tracker to enable cost accounting. Currently, the only entry point is the CLI (`cli.py`).

We need to expose two interfaces: a REST API for programmatic consumption and a simple HTML web page for manual data extraction. Both must use the same underlying extraction pipeline and integrate with the existing token tracking.

## Goals / Non-Goals

**Goals:**
- Expose extraction capabilities via HTTP (REST API for integrations team)
- Provide a simple single-page interface for non-technical users (ops team)
- Maintain token tracking for all extractions (including through web layer)
- Support deployment behind a reverse proxy (configurable host/port only)
- Keep implementation simple and maintainable for a small team

**Non-Goals:**
- Authentication, rate limiting, multi-tenancy (handled by reverse proxy)
- WebSockets, background workers, or session database
- Complex UI features or styling (single HTML page is sufficient)
- Significant changes to core extraction pipeline

## Decisions

**1. Web Framework: FastAPI**
- **Decision**: Use FastAPI as the web framework
- **Rationale**: FastAPI has native Pydantic v2 integration, automatic OpenAPI docs generation (requirement from integrations team), and is lightweight. No async/background task complexity needed.
- **Alternative Considered**: Flask (simpler but less ergonomic with Pydantic), Django (overkill for this scope)

**2. Server Entry Point: CLI Subcommand**
- **Decision**: Add `docextract serve` subcommand to start the server
- **Rationale**: Keeps all entry points centralized in the CLI, simpler deployment (single Python module), cleaner than `python -m docextract.server`. The serve command can pass host/port arguments.
- **Alternative Considered**: Separate entry point (`python -m docextract.server`), less discoverable

**3. Web UI: Self-Contained HTML**
- **Decision**: Serve a single static HTML file with embedded CSS and vanilla JavaScript
- **Rationale**: No npm/webpack build pipeline (as per spec requirement), simple to maintain, fast to load. The server can serve this from a route or inline it in the Python code.
- **Alternative Considered**: Separate HTML file in `static/`, external build pipeline (violates requirements)

**4. API Structure**
- **Route**: `POST /extract` accepts document text, returns extraction result
- **Request**: `{"text": "...document text..."}`
- **Response**: `{"result": {...}, "metadata": {"tokens_used": N}}`
- **Auto-generated docs**: FastAPI provides OpenAPI spec at `/openapi.json` and interactive docs at `/docs`
- **Error handling**: Proper HTTP status codes (400 for bad input, 500 for extraction errors)

**5. Token Tracking Integration**
- **Decision**: Reuse existing token tracker; all extractions go through the pipeline unchanged
- **Rationale**: No special handling needed. The web layer just calls the pipeline, which already wraps all LLM calls with the tracker.

**6. Configuration**
- **Decision**: Host and port configurable via CLI flags or environment variables
- **Rationale**: Matches deployment requirement (runs behind reverse proxy, no TLS/auth in server)

## Risks / Trade-offs

| Risk | Mitigation |
|------|-----------|
| **HTML/JS complexity** → UI becomes hard to maintain | Keep UI minimal: paste box + extract button + results display. No state management beyond form input. |
| **Unvalidated user input** → Injection or DoS | Validate input length before sending to LLM. Proper error handling in Flask/FastAPI. |
| **Token tracking missed** → Cost accounting breaks | Pipeline integration ensures all LLM calls tracked. No raw provider instantiation in web layer. |
| **Framework choice wrong** → Costly to change | FastAPI is stable and widely used. Low switching cost if needed later. |

## Migration Plan

1. Add FastAPI as a dependency (lightweight, fast install)
2. Create new module: `src/docextract/server/` with app initialization and routes
3. Create `src/docextract/server/api.py` for extraction endpoint
4. Create `src/docextract/server/ui.py` for HTML UI serving
5. Update CLI to add `serve` subcommand pointing to `server` module
6. Add integration tests for API and smoke test for UI
7. Update README with server startup instructions and API docs link

No rollback needed; server is additive (CLI behavior unchanged).

## Open Questions

- Should the HTML file be embedded in the Python code or loaded from disk? (Embedded is simpler; loaded from disk is more maintainable)
- What document size limits should we enforce? (Recommend: reasonable LLM context limit, e.g., 50k chars)
