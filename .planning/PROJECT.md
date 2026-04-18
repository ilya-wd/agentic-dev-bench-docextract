# DocExtract Web Interface

## What This Is

DocExtract is a document-to-structured-data extraction pipeline that uses LLMs. It currently runs as a CLI tool. We're adding a web interface with both an HTTP API for programmatic access (integrations team) and a browser-based UI for manual document pasting (ops team).

## Core Value

The extraction pipeline stays exactly as-is — token tracking, retry logic, validation all work the same. The web layer is a thin adapter that exposes existing functionality over HTTP.

## Requirements

### Validated

<!-- Existing capabilities confirmed working in codebase -->

- ✓ Document extraction from text and markdown files — existing
- ✓ Provider-agnostic LLM abstraction with OpenAI implementation — existing
- ✓ Pydantic v2 schema validation for extraction results — existing
- ✓ Token usage tracking to SQLite database — existing
- ✓ Structured logging with JSON output — existing
- ✓ Retry logic for failed extractions with validation feedback — existing
- ✓ CLI interface via Click framework — existing
- ✓ Invoice extraction schema (line items, totals, dates) — existing

### Active

<!-- Current milestone scope: web interface from spec 06 -->

- [ ] HTTP API endpoint accepting document text as JSON input
- [ ] API returns extraction result as JSON with proper HTTP status codes
- [ ] Auto-generated OpenAPI documentation for API consumers
- [ ] Web page for pasting document text and viewing extraction results
- [ ] Web UI shows both formatted JSON and structured display (toggle)
- [ ] `docextract serve` CLI subcommand to start web server
- [ ] Server configuration for host and port
- [ ] FastAPI framework integration (Pydantic v2 compatible)
- [ ] All web-layer extractions go through existing token tracker
- [ ] API integration tests with recorded LLM responses
- [ ] Documentation for starting server and using API

### Out of Scope

- Authentication or authorization — will deploy behind reverse proxy
- Rate limiting or request throttling — handled by reverse proxy
- Multi-tenancy or user management — single-tenant deployment
- JavaScript build pipeline — web page uses self-contained HTML
- WebSockets or async background workers — keep it simple
- Database-backed session management — stateless requests
- TLS/HTTPS handling — reverse proxy responsibility
- CORS configuration beyond defaults — proxy handles this
- Request size limits beyond framework defaults — not needed for now

## Context

**Drivers:**
- Integrations team building TypeScript pipeline needs HTTP endpoint (high priority)
- Ops team wants browser-based interface for ad-hoc extractions (nice-to-have)

**Current State:**
- CLI tool (`docextract extract <file>`) works well for local use
- Existing architecture is synchronous, layered pipeline with decorator-based observability
- All code uses Python 3.12+, Pydantic v2, Click for CLI, OpenAI SDK for LLM calls
- Tests use recorded LLM responses for fast, deterministic execution

**Technical Environment:**
- Python 3.14.2, managed with uv package manager
- Pydantic 2.0+, Click 8.0+, structlog for logging
- pytest for testing with recorded fixtures
- Deployment will be behind reverse proxy (handles TLS, auth)

**Known Patterns:**
- Token tracker decorator wraps LLM clients (must preserve for web layer)
- CLI uses Click commands (`extract` exists, adding `serve`)
- Tests use `DOCEXTRACT_RECORD=1` to capture LLM responses
- No async code anywhere — synchronous architecture is intentional (see ADR)

## Constraints

- **Tech Stack**: Must use FastAPI (Pydantic v2 compatible, auto OpenAPI docs)
- **Architecture**: Synchronous only — no async/await (matches existing codebase)
- **Dependencies**: No JavaScript tooling or build pipeline (spec requirement)
- **Code Organization**: Fit into existing structure naturally, don't reorganize
- **Observability**: All extractions must use existing token tracker
- **Testing**: API needs integration tests; web page needs smoke test
- **Documentation**: Server startup and API usage must be documented

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| FastAPI framework | Pydantic v2 native, auto OpenAPI docs, familiar to team | — Pending |
| `docextract serve` subcommand | Consistent with existing CLI patterns, discoverable | — Pending |
| Self-contained HTML for web page | Avoids JavaScript build complexity, meets spec constraint | — Pending |
| Standard HTTP status codes | 400/422 for bad input, 500 for failures — REST best practices | — Pending |
| Toggle UI between JSON/structured | Serves both technical and non-technical users | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-04-18 after initialization*
