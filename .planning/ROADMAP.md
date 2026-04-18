# Roadmap: DocExtract Web Interface

## Overview

Transform DocExtract from CLI-only to web-enabled by adding a thin HTTP/UI layer over the existing extraction pipeline. Four phases deliver: (1) FastAPI foundation with serve command, (2) JSON API endpoint with OpenAPI docs, (3) self-contained web UI for manual extraction, (4) tests and documentation. All web requests flow through existing token tracker and orchestrator.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Server Foundation** - FastAPI integration and CLI serve subcommand
- [x] **Phase 2: HTTP API Endpoint** - JSON API with OpenAPI docs and error handling
- [x] **Phase 3: Web UI** - Browser-based extraction interface with dual views
- [ ] **Phase 4: Testing & Documentation** - Integration tests and usage docs

## Phase Details

### Phase 1: Server Foundation
**Goal**: Server infrastructure ready to accept requests and route to existing pipeline
**Depends on**: Nothing (first phase)
**Requirements**: SRV-01, SRV-02, SRV-03, SRV-04, SRV-05, SRV-06
**Success Criteria** (what must be TRUE):
  1. `docextract serve` command starts FastAPI server on specified host and port
  2. Server accepts HTTP requests and routes them to existing Orchestrator
  3. All extraction requests go through existing token tracker
  4. Server fits into codebase without reorganizing existing structure
**Plans**: 2 plans

Plans:
- [x] 01-01-PLAN.md — FastAPI integration and serve CLI subcommand
- [x] 01-02-PLAN.md — Wire server to existing Orchestrator and TokenTracker

### Phase 2: HTTP API Endpoint
**Goal**: Programmatic JSON API for integrations team with full error handling
**Depends on**: Phase 1
**Requirements**: API-01, API-02, API-03, API-04, API-05, API-06, API-07, API-08
**Success Criteria** (what must be TRUE):
  1. POST endpoint accepts document text as JSON and returns extraction results
  2. API response includes token usage metrics alongside structured data
  3. Server returns appropriate HTTP codes (400 for bad JSON, 422 for invalid content, 500 for failures)
  4. OpenAPI documentation accessible at `/docs` endpoint with interactive exploration
**Plans**: 1 plan
**UI hint**: yes

Plans:
- [x] 02-01-PLAN.md — Enhanced error handling and comprehensive token metrics

### Phase 3: Web UI
**Goal**: Browser-based interface for ops team to paste documents and view extractions
**Depends on**: Phase 2
**Requirements**: UI-01, UI-02, UI-03, UI-04, UI-05, UI-06, UI-07
**Success Criteria** (what must be TRUE):
  1. User can paste document text into textarea and submit for extraction
  2. User can view extraction results in formatted JSON view
  3. User can toggle to structured field view showing data in readable format
  4. User sees clear error messages when extraction fails
  5. Web page works as self-contained HTML without JavaScript build pipeline
**Plans**: 1 plan
**UI hint**: yes

Plans:
- [x] 03-01-PLAN.md — Self-contained HTML interface with dual-view extraction results

### Phase 4: Testing & Documentation
**Goal**: Integration tests validate API behavior and documentation enables adoption
**Depends on**: Phase 3
**Requirements**: TEST-01, TEST-02, TEST-03, TEST-04, DOC-01, DOC-02, DOC-03
**Success Criteria** (what must be TRUE):
  1. API integration test with recorded LLM response verifies extraction works end-to-end
  2. Tests confirm token tracking and error handling (400, 422, 500) work correctly
  3. Web page smoke test confirms page loads successfully
  4. README documents server startup and API usage with practical examples
**Plans**: 2 plans

Plans:
- [x] 04-01-PLAN.md — API integration tests with recorded LLM responses
- [ ] 04-02-PLAN.md — README documentation for server and API usage

## Progress

**Execution Order:**
Phases execute in numeric order: 1 → 2 → 3 → 4

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Server Foundation | 2/2 | Complete | 2026-04-18 |
| 2. HTTP API Endpoint | 1/1 | Complete | 2026-04-18 |
| 3. Web UI | 1/1 | Complete | 2026-04-18 |
| 4. Testing & Documentation | 1/2 | In progress | - |
