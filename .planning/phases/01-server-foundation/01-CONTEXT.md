# Phase 1: Server Foundation - Context

**Gathered:** 2026-04-18
**Status:** Ready for planning
**Mode:** Auto-generated (infrastructure phase)

<domain>
## Phase Boundary

Server infrastructure ready to accept requests and route to existing pipeline. Integrate FastAPI framework into the project with a `docextract serve` CLI subcommand that starts a web server. The server must accept HTTP requests and route extraction requests to the existing Orchestrator, ensuring all requests flow through the existing token tracker. Server implementation fits into current codebase structure without reorganization.

</domain>

<decisions>
## Implementation Decisions

### Claude's Discretion
All implementation choices are at Claude's discretion — pure infrastructure phase. Use ROADMAP phase goal, success criteria, and codebase conventions to guide decisions.

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- **CLI framework**: Click-based command structure in `src/docextract/cli.py`
- **Pipeline orchestrator**: `src/docextract/pipeline/orchestrator.py` — extraction loop with retry logic
- **Token tracker**: `src/docextract/observability/tracker.py` and decorator in `src/docextract/llm/token_tracker.py`
- **LLM abstraction**: `src/docextract/llm/base.py` defines `LLMClient` interface
- **Schemas**: Pydantic v2 models in `src/docextract/schemas/`

### Established Patterns
- **Package manager**: uv (Astral's fast Python package manager)
- **Python version**: 3.14.2 (minimum 3.12)
- **Validation**: Pydantic 2.0+ for all data modeling
- **CLI structure**: Click 8.0+ for command-line interface
- **Synchronous architecture**: No async/await anywhere (intentional design choice per ADR)
- **Testing**: pytest with recorded LLM responses (`DOCEXTRACT_RECORD=1`)
- **Observability**: Structured logging via structlog, token tracking via decorator pattern

### Integration Points
- **CLI entry point**: `src/docextract/cli.py` — add `serve` subcommand here
- **Orchestrator**: `src/docextract/pipeline/orchestrator.py` — call this for extractions
- **Token tracking**: All LLM calls must use the token tracker decorator
- **Project structure**: New web server code should fit into existing `src/docextract/` without reorganization

</code_context>

<specifics>
## Specific Ideas

No specific requirements — infrastructure phase. Refer to ROADMAP phase description and success criteria:
- SRV-01: FastAPI framework integrated into project
- SRV-02: CLI has `serve` subcommand to start web server
- SRV-03: Server accepts `--host` flag for binding address (default: 127.0.0.1)
- SRV-04: Server accepts `--port` flag for port number (default: 8000)
- SRV-05: Server uses existing Orchestrator for all extractions
- SRV-06: Server fits into existing codebase structure naturally

</specifics>

<deferred>
## Deferred Ideas

None — infrastructure phase with clear technical requirements.

</deferred>
