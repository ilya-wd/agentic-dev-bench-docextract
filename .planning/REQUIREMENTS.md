# Requirements: DocExtract Web Interface

**Defined:** 2026-04-18
**Core Value:** The extraction pipeline stays exactly as-is — token tracking, retry logic, validation all work the same. The web layer is a thin adapter that exposes existing functionality over HTTP.

## v1 Requirements

Requirements for initial release. Each maps to roadmap phases.

### API Endpoint

- [ ] **API-01**: Server accepts POST requests with document text in JSON body
- [ ] **API-02**: Server returns extraction result as JSON with structured data
- [x] **API-03**: Server includes token usage metrics in API response
- [x] **API-04**: Server returns 400 for malformed JSON input
- [x] **API-05**: Server returns 422 for invalid document content
- [x] **API-06**: Server returns 500 for extraction failures with clear error message
- [ ] **API-07**: Server generates OpenAPI specification at `/docs` endpoint
- [ ] **API-08**: All API extractions go through existing token tracker

### Web UI

- [ ] **UI-01**: Web page renders with textarea for document input
- [ ] **UI-02**: Web page has submit button that triggers extraction
- [ ] **UI-03**: Web page displays extraction results in formatted JSON view
- [ ] **UI-04**: Web page displays extraction results in structured field view
- [ ] **UI-05**: Web page has toggle to switch between JSON and structured views
- [ ] **UI-06**: Web page shows clear error messages when extraction fails
- [ ] **UI-07**: Web page is self-contained HTML (no JavaScript build required)

### Server Infrastructure

- [x] **SRV-01**: FastAPI framework integrated into project
- [x] **SRV-02**: CLI has `serve` subcommand to start web server
- [x] **SRV-03**: Server accepts `--host` flag for binding address (default: 127.0.0.1)
- [x] **SRV-04**: Server accepts `--port` flag for port number (default: 8000)
- [x] **SRV-05**: Server uses existing Orchestrator for all extractions
- [x] **SRV-06**: Server fits into existing codebase structure naturally

### Quality & Documentation

- [x] **TEST-01**: API endpoint has integration test with recorded LLM response
- [x] **TEST-02**: API endpoint test verifies token tracking works
- [x] **TEST-03**: API endpoint test verifies error handling (400, 422, 500)
- [x] **TEST-04**: Web page has smoke test that page loads successfully
- [ ] **DOC-01**: README documents how to start the server
- [ ] **DOC-02**: README documents API endpoint usage with examples
- [ ] **DOC-03**: OpenAPI docs provide interactive API exploration

## v2 Requirements

Deferred to future release. Tracked but not in current roadmap.

### Enhanced Configuration

- **CFG-01**: CORS settings for cross-origin requests
- **CFG-02**: Request size limits to prevent abuse
- **CFG-03**: Custom token database path for server mode

### Additional Features

- **FEAT-01**: Batch upload endpoint for multiple documents
- **FEAT-02**: Export extraction results as CSV
- **FEAT-03**: Support for file upload (not just text paste)
- **FEAT-04**: Extraction history view in web UI

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| Authentication/authorization | Will deploy behind reverse proxy that handles this |
| Rate limiting | Reverse proxy responsibility |
| Multi-tenancy | Single-tenant deployment model |
| JavaScript build pipeline | Spec requirement: self-contained HTML only |
| WebSockets or async workers | Keep it simple; synchronous architecture |
| Database-backed sessions | Stateless requests match existing architecture |
| TLS/HTTPS handling | Reverse proxy handles termination |
| Async/await code | Intentional synchronous design (see ADR) |
| Reorganizing existing codebase | Web layer fits into current structure |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| API-01 | Phase 2 | Pending |
| API-02 | Phase 2 | Pending |
| API-03 | Phase 2 | Complete |
| API-04 | Phase 2 | Complete |
| API-05 | Phase 2 | Complete |
| API-06 | Phase 2 | Complete |
| API-07 | Phase 2 | Pending |
| API-08 | Phase 2 | Pending |
| UI-01 | Phase 3 | Pending |
| UI-02 | Phase 3 | Pending |
| UI-03 | Phase 3 | Pending |
| UI-04 | Phase 3 | Pending |
| UI-05 | Phase 3 | Pending |
| UI-06 | Phase 3 | Pending |
| UI-07 | Phase 3 | Pending |
| SRV-01 | Phase 1 | Complete |
| SRV-02 | Phase 1 | Complete |
| SRV-03 | Phase 1 | Complete |
| SRV-04 | Phase 1 | Complete |
| SRV-05 | Phase 1 | Complete |
| SRV-06 | Phase 1 | Complete |
| TEST-01 | Phase 4 | Complete |
| TEST-02 | Phase 4 | Complete |
| TEST-03 | Phase 4 | Complete |
| TEST-04 | Phase 4 | Complete |
| DOC-01 | Phase 4 | Pending |
| DOC-02 | Phase 4 | Pending |
| DOC-03 | Phase 4 | Pending |

**Coverage:**
- v1 requirements: 27 total
- Mapped to phases: 27 (100%)
- Unmapped: 0

---
*Requirements defined: 2026-04-18*
*Last updated: 2026-04-18 after roadmap creation*
