# Phase 2: HTTP API Endpoint - Context

**Gathered:** 2026-04-18
**Status:** Ready for planning
**Mode:** Auto-generated (infrastructure phase)

<domain>
## Phase Boundary

Programmatic JSON API for integrations team with full error handling. Enhance the existing POST /extract endpoint with proper error handling (400 for bad JSON, 422 for invalid content, 500 for failures), include token usage metrics in responses, and ensure OpenAPI documentation is accessible and interactive at `/docs` endpoint.

</domain>

<decisions>
## Implementation Decisions

### Claude's Discretion
All implementation choices are at Claude's discretion — pure infrastructure phase. Use ROADMAP phase goal, success criteria, and codebase conventions to guide decisions.

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- **FastAPI app**: `src/docextract/web/app.py` — existing FastAPI application with /health and /extract endpoints
- **Extraction models**: Pydantic models for ExtractionRequest and ExtractionResponse already defined
- **Orchestrator integration**: POST /extract endpoint already calls orchestrator.extract()
- **Token tracker**: Existing token tracking infrastructure in `src/docextract/observability/tracker.py`
- **Error types**: ExtractionError defined in pipeline module

### Established Patterns
- **Pydantic v2**: All models use Pydantic v2 for validation
- **Synchronous architecture**: No async/await (intentional design)
- **FastAPI conventions**: Standard FastAPI error handling with HTTPException
- **OpenAPI auto-generation**: FastAPI automatically generates OpenAPI docs at /docs

### Integration Points
- **Error handling**: Add proper HTTPException responses with appropriate status codes
- **Token metrics**: Need to extract token usage from orchestrator/tracker and include in response
- **OpenAPI enhancement**: May need to add response models, descriptions, and examples

</code_context>

<specifics>
## Specific Ideas

Phase requirements to address:
- API-01: Server accepts POST requests with document text in JSON body (already done in Phase 1)
- API-02: Server returns extraction result as JSON with structured data (already done in Phase 1)
- API-03: Server includes token usage metrics in API response
- API-04: Server returns 400 for malformed JSON input
- API-05: Server returns 422 for invalid document content
- API-06: Server returns 500 for extraction failures with clear error message
- API-07: Server generates OpenAPI specification at `/docs` endpoint (already done by FastAPI)
- API-08: All API extractions go through existing token tracker (already done in Phase 1)

Focus areas:
- Enhanced error handling with proper HTTP status codes
- Token usage metrics in response
- Clear error messages
- OpenAPI documentation completeness

</specifics>

<deferred>
## Deferred Ideas

None — infrastructure phase with clear requirements.

</deferred>
