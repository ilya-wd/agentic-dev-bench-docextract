# Phase 3: Web UI - Context

**Gathered:** 2026-04-18
**Status:** Ready for planning
**Mode:** Auto-generated (straightforward UI phase)

<domain>
## Phase Boundary

Browser-based interface for ops team to paste documents and view extractions. Create a self-contained HTML page served by FastAPI with a textarea for document input, submit button, and dual-mode result display (formatted JSON view and structured field view with toggle). Must work without JavaScript build pipeline.

</domain>

<decisions>
## Implementation Decisions

### UI Implementation
- Self-contained HTML with inline JavaScript (no build pipeline required per spec)
- Textarea for document text input
- Submit button triggers POST to /extract endpoint
- Two view modes: JSON (formatted) and Structured (human-readable fields)
- Toggle button switches between views
- Error messages displayed clearly when extraction fails
- Responsive layout that works on desktop browsers

### Technical Approach
- Serve HTML from FastAPI root route (GET /)
- Use fetch API to call POST /extract from the browser
- Vanilla JavaScript for interactivity (no frameworks)
- Inline CSS for styling (no external stylesheets)
- Display loading state during extraction
- Show token usage metrics alongside results

### Claude's Discretion
- Exact styling and layout details
- Color scheme and visual design
- Specific formatting of structured view
- Error message presentation style

</decisions>

<code_context>
## Existing Code Insights

### Reusable Assets
- **FastAPI app**: `src/docextract/web/app.py` — add GET / route for HTML page
- **API endpoint**: POST /extract already implemented and working
- **Response format**: ExtractionResponse with invoice, session_id, attempts, total_tokens, total_latency_ms, source
- **Error handling**: Proper HTTP status codes (400/422/500) already implemented

### Established Patterns
- FastAPI route decorators: `@app.get("/")` for HTML serving
- Response models: Return HTMLResponse for HTML content
- Self-contained content: All HTML, CSS, JS in single response

### Integration Points
- **Root route**: Add GET / route to serve HTML page
- **API consumption**: HTML page calls existing POST /extract via fetch
- **Error display**: Parse HTTP error responses and show to user

</code_context>

<specifics>
## Specific Ideas

Phase requirements:
- UI-01: Web page renders with textarea for document input
- UI-02: Web page has submit button that triggers extraction
- UI-03: Web page displays extraction results in formatted JSON view
- UI-04: Web page displays extraction results in structured field view
- UI-05: Web page has toggle to switch between JSON and structured views
- UI-06: Web page shows clear error messages when extraction fails
- UI-07: Web page is self-contained HTML (no JavaScript build required)

Constraints from spec:
- No JavaScript build pipeline (spec requirement)
- Self-contained HTML
- Must work for ops team (non-technical users)

</specifics>

<deferred>
## Deferred Ideas

Features not in scope for this phase:
- File upload (just paste text for now)
- Extraction history
- CSV export
- Authentication
- Multiple document batch processing

</deferred>
