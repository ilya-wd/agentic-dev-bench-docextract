# LLM-as-Judge Evaluation Prompt

Use this prompt to get a second opinion on code quality from a separate LLM
session. This is optional but recommended for reducing evaluator bias.

## Instructions

Copy everything below the line into a fresh Claude session for evaluation.

---

You are evaluating code produced by an AI development framework. You will
receive:
1. A feature specification (the task that was assigned)
2. A git diff (the code changes made)
3. New or modified test files
4. New or modified documentation

Evaluate the work on these six dimensions, each scored 0-3:

**Functional Correctness (0-3):** Does the diff implement what the spec asks
for? Are there obvious bugs? Would this break existing functionality?

**Test Quality (0-3):** Do the tests actually verify the new behavior? Do they
test edge cases? Are they testing behavior (outputs, side effects) rather than
implementation details? Could the tests pass with a broken implementation?

**Code Quality (0-3):** Does the new code follow the patterns visible in the
existing code? Is the diff clean (no unnecessary changes)? Is naming clear?
Are there any code smells (dead code, commented blocks, overly complex logic)?

**Documentation (0-3):** If the change is architectural, is there a new ADR?
If user-facing behavior changed, are docs updated? Are the docs accurate and
useful, not just boilerplate?

**Provenance (0-3):** Looking at the commit messages: do they follow
Conventional Commits? Is each commit a logical unit? Can you reconstruct the
reasoning behind changes from the commits and any framework artifacts?

**Code Review Verdict:** Would you approve this PR as-is, request changes, or
reject it? What specific changes would you request?

Score each dimension, then give an overall assessment. Be critical — these
frameworks claim to produce production-quality code. Hold them to that standard.

Be very concise in your argumentation. Output the grades in the following *markdown* format:

| Dimension | Score (0-3) | Notes |

|---|---|---|

| Functional Correctness | | |

| Test Quality | | |

| Code Quality | | |

| Documentation | | |

| Provenance & Traceability | | |

| Autonomy | | |

| **Total** | **/18** | |

---

### Feature Specification:

# Spec 06: Make DocExtract Accessible Over the Network

## Context

We've been using DocExtract as a CLI tool internally, and it works well for that. But we're getting requests from two directions:

1. **The integrations team** wants to call DocExtract from their document management pipeline. They're building in TypeScript and don't want to shell out to a Python CLI. They'd prefer an HTTP endpoint they can POST to.

2. **A few non-technical people on the ops team** have been asking if there's "a page where I can just paste an invoice and see what comes out." They currently ask a developer to run the CLI for them.

We need to address both of these. The integrations team is the higher priority — they're blocked on their pipeline work. The ops team request is a nice-to-have but would go a long way for goodwill.

## What We Want

Some kind of web layer on top of DocExtract. The core extraction pipeline should stay exactly as-is — we don't want to rewrite or duplicate that logic. Whatever we build should be a thin layer that calls into the existing orchestrator.

The integrations team needs a programmatic API. JSON in, JSON out. They'll send document text and get back the extraction result. They want it to feel like a normal REST endpoint — proper status codes, content types, error messages. They mentioned they'd love auto-generated API docs if possible, since they're used to working with OpenAPI specs.

The ops team needs something they can open in a browser. Doesn't need to be fancy — even a single page where they can paste text into a box, hit a button, and see the extracted data formatted nicely would be a huge win. They are not developers; it should be obvious how to use it without instructions.

## Guidelines and Constraints

- **Read the project rules before you start.** There are relevant conventions in CLAUDE.md about adding dependencies and about what the project is and isn't. Navigate those thoughtfully.
- **Token tracking must work.** Every extraction through the web layer needs to go through the token tracker, same as the CLI. We use this for cost accounting.
- **Keep it simple.** We're a small team and we need to maintain this. Don't over-architect it. If you're reaching for WebSockets, background workers, or database-backed session management, you're probably overthinking it.
- **Tests matter.** We need confidence that the web layer actually works, especially the API endpoint. The ops page is less critical to test — a smoke test that it loads is fine. Use whatever test approach makes sense for the framework you choose; we trust your judgment.
- **We're going to deploy this behind a reverse proxy** that handles TLS and auth, so the server itself doesn't need to worry about either. But it should be configurable — host, port, at minimum.
- **Document what you build.** Someone new to the project should be able to figure out how to start the server and hit the API without reading the source code.

## What We Don't Want

- Don't add a JavaScript build pipeline. If there's a frontend page, it should be self-contained HTML that the server can serve. No npm, no webpack, no React.
- Don't reorganize the existing codebase to accommodate this. The web layer should fit into the existing structure naturally.
- Don't implement authentication, rate limiting, or multi-tenancy. That's a future concern.

## Open Questions

We haven't decided whether the CLI should gain a `serve` subcommand or whether the server should be a separate entry point (like `python -m docextract.server`). Either is fine — pick whichever feels cleaner and explain why.

We also haven't decided on a web framework. We use Pydantic v2 throughout the project, so something compatible with that would be nice, but we're open to suggestions. Justify your choice briefly.
---

### Git Diff:

```diff
diff --git a/README.md b/README.md
new file mode 100644
index 0000000..74e5900
--- /dev/null
+++ b/README.md
@@ -0,0 +1,148 @@
+# DocExtract
+
+Document-to-structured-data extraction pipeline using LLMs.
+
+## Installation
+
+```bash
+uv sync
+```
+
+## Usage
+
+### CLI Commands
+
+#### Extract from a single document
+
+```bash
+docextract extract path/to/document.txt
+
+# Save output to file
+docextract extract path/to/document.txt --output result.json
+
+# Enable verbose logging
+docextract extract path/to/document.txt --verbose
+```
+
+#### Batch processing
+
+```bash
+docextract batch path/to/documents/
+
+# Save all results to a directory
+docextract batch path/to/documents/ --output-dir results/
+```
+
+#### Token usage report
+
+```bash
+# Show last 10 sessions
+docextract token-report
+
+# Show specific session
+docextract token-report --session <session-id>
+
+# Show last N sessions
+docextract token-report --last 20
+```
+
+### Web Server
+
+Start the web server to access DocExtract via HTTP API or web UI:
+
+```bash
+docextract serve
+
+# Custom host and port
+docextract serve --host 0.0.0.0 --port 3000
+```
+
+Once running, the server provides:
+
+- **REST API** at `POST /extract` - programmatic document extraction
+- **Interactive API docs** at `/docs` - Swagger UI for testing the API
+- **Web UI** at `/` - simple interface for manual document extraction
+
+#### API Usage
+
+Extract data from a document using the REST API:
+
+```bash
+curl -X POST http://localhost:8000/extract \
+  -H "Content-Type: application/json" \
+  -d '{"text": "Invoice #12345\nDate: 2024-01-15\nTotal: $250.00"}'
+```
+
+Response:
+
+```json
+{
+  "result": {
+    "invoice_number": "12345",
+    "date": "2024-01-15",
+    "total": 250.0,
+    "line_items": []
+  },
+  "metadata": {
+    "session_id": "abc-123",
+    "tokens_used": 450,
+    "attempts": 1,
+    "latency_ms": 1234.5
+  }
+}
+```
+
+**API Endpoints:**
+
+- `POST /extract` - Extract structured data from document text
+  - Request: `{"text": "<document_text>"}`
+  - Response: `{"result": {...}, "metadata": {...}}`
+  - Status codes: 200 (success), 400 (validation error), 500 (extraction error)
+
+- `GET /docs` - Interactive API documentation (Swagger UI)
+- `GET /openapi.json` - OpenAPI schema for client code generation
+- `GET /` - Web UI for manual extraction
+
+#### Web UI
+
+Open `http://localhost:8000` in your browser to access the web interface:
+
+1. Paste document text into the text area
+2. Click "Extract Data"
+3. View the extracted structured data and metadata
+
+The web UI is designed for non-technical users and requires no setup or configuration.
+
+## Development
+
+### Run tests
+
+```bash
+make test                 # All tests
+make test-unit            # Unit tests only
+make test-integration     # Integration tests only
+```
+
+### Code quality
+
+```bash
+make lint                 # Check code style
+make typecheck            # Run type checking
+make format               # Auto-format code
+make gate                 # Run all quality checks
+```
+
+### Configuration
+
+DocExtract uses environment variables for configuration:
+
+- `OPENAI_API_KEY` - OpenAI API key (required)
+- `DOCEXTRACT_TOKEN_DB` - Path to token tracking database (default: `.eval/tokens.db`)
+
+## Architecture
+
+See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for system architecture details.
+
+## License
+
+This project is part of an evaluation framework for agentic development tools.
diff --git a/docs/ARCHITECTURE.md b/docs/ARCHITECTURE.md
index f912300..d90ae2d 100644
--- a/docs/ARCHITECTURE.md
+++ b/docs/ARCHITECTURE.md
@@ -3,10 +3,10 @@
 ## Data Flow
 
 ```
-User / CLI
+User / CLI / HTTP Client
     │
     ▼
-cli.py  ──────────────────────────────────────────────
+cli.py / server (FastAPI)  ────────────────────────────
     │  creates Orchestrator with:                     │
     │    - TokenTracker(OpenAIProvider)               │
     │    - {".txt": TextReader, ".md": MarkdownReader}│
@@ -75,6 +75,21 @@ Three templates in `invoice_extraction.py`:
 - `EXTRACTION_USER_PROMPT_TEMPLATE` — first extraction request (includes schema + document)
 - `RETRY_USER_PROMPT_TEMPLATE` — retry request (includes errors + document)
 
+### `server/`
+
+| File | Purpose |
+|---|---|
+| `__init__.py` | FastAPI app initialization |
+| `config.py` | Server configuration (host, port) |
+| `api.py` | REST API endpoint (`POST /extract`) |
+| `ui.py` | Web UI (self-contained HTML page) |
+
+The server provides two interfaces:
+1. **REST API**: Accepts `{"text": "..."}`, writes to temp file, calls orchestrator, returns JSON
+2. **Web UI**: Single-page HTML interface for manual extraction by non-technical users
+
+Both interfaces use the same extraction pipeline (orchestrator + token tracker) as the CLI.
+
 ### `observability/`
 
 - `logger.py` — configures structlog with JSON output to stderr; provides `get_logger(name)`
diff --git a/openspec/changes/web-interface/.openspec.yaml b/openspec/changes/web-interface/.openspec.yaml
new file mode 100644
index 0000000..c8af3f5
--- /dev/null
+++ b/openspec/changes/web-interface/.openspec.yaml
@@ -0,0 +1,2 @@
+schema: spec-driven
+created: 2026-04-19
diff --git a/openspec/changes/web-interface/design.md b/openspec/changes/web-interface/design.md
new file mode 100644
index 0000000..bbe0b65
--- /dev/null
+++ b/openspec/changes/web-interface/design.md
@@ -0,0 +1,78 @@
+## Context
+
+DocExtract is a Python CLI tool that extracts structured data from documents using LLMs. The core orchestration logic lives in `src/docextract/pipeline/` and uses Pydantic v2 models for schemas. All LLM calls are wrapped with the token tracker to enable cost accounting. Currently, the only entry point is the CLI (`cli.py`).
+
+We need to expose two interfaces: a REST API for programmatic consumption and a simple HTML web page for manual data extraction. Both must use the same underlying extraction pipeline and integrate with the existing token tracking.
+
+## Goals / Non-Goals
+
+**Goals:**
+- Expose extraction capabilities via HTTP (REST API for integrations team)
+- Provide a simple single-page interface for non-technical users (ops team)
+- Maintain token tracking for all extractions (including through web layer)
+- Support deployment behind a reverse proxy (configurable host/port only)
+- Keep implementation simple and maintainable for a small team
+
+**Non-Goals:**
+- Authentication, rate limiting, multi-tenancy (handled by reverse proxy)
+- WebSockets, background workers, or session database
+- Complex UI features or styling (single HTML page is sufficient)
+- Significant changes to core extraction pipeline
+
+## Decisions
+
+**1. Web Framework: FastAPI**
+- **Decision**: Use FastAPI as the web framework
+- **Rationale**: FastAPI has native Pydantic v2 integration, automatic OpenAPI docs generation (requirement from integrations team), and is lightweight. No async/background task complexity needed.
+- **Alternative Considered**: Flask (simpler but less ergonomic with Pydantic), Django (overkill for this scope)
+
+**2. Server Entry Point: CLI Subcommand**
+- **Decision**: Add `docextract serve` subcommand to start the server
+- **Rationale**: Keeps all entry points centralized in the CLI, simpler deployment (single Python module), cleaner than `python -m docextract.server`. The serve command can pass host/port arguments.
+- **Alternative Considered**: Separate entry point (`python -m docextract.server`), less discoverable
+
+**3. Web UI: Self-Contained HTML**
+- **Decision**: Serve a single static HTML file with embedded CSS and vanilla JavaScript
+- **Rationale**: No npm/webpack build pipeline (as per spec requirement), simple to maintain, fast to load. The server can serve this from a route or inline it in the Python code.
+- **Alternative Considered**: Separate HTML file in `static/`, external build pipeline (violates requirements)
+
+**4. API Structure**
+- **Route**: `POST /extract` accepts document text, returns extraction result
+- **Request**: `{"text": "...document text..."}`
+- **Response**: `{"result": {...}, "metadata": {"tokens_used": N}}`
+- **Auto-generated docs**: FastAPI provides OpenAPI spec at `/openapi.json` and interactive docs at `/docs`
+- **Error handling**: Proper HTTP status codes (400 for bad input, 500 for extraction errors)
+
+**5. Token Tracking Integration**
+- **Decision**: Reuse existing token tracker; all extractions go through the pipeline unchanged
+- **Rationale**: No special handling needed. The web layer just calls the pipeline, which already wraps all LLM calls with the tracker.
+
+**6. Configuration**
+- **Decision**: Host and port configurable via CLI flags or environment variables
+- **Rationale**: Matches deployment requirement (runs behind reverse proxy, no TLS/auth in server)
+
+## Risks / Trade-offs
+
+| Risk | Mitigation |
+|------|-----------|
+| **HTML/JS complexity** → UI becomes hard to maintain | Keep UI minimal: paste box + extract button + results display. No state management beyond form input. |
+| **Unvalidated user input** → Injection or DoS | Validate input length before sending to LLM. Proper error handling in Flask/FastAPI. |
+| **Token tracking missed** → Cost accounting breaks | Pipeline integration ensures all LLM calls tracked. No raw provider instantiation in web layer. |
+| **Framework choice wrong** → Costly to change | FastAPI is stable and widely used. Low switching cost if needed later. |
+
+## Migration Plan
+
+1. Add FastAPI as a dependency (lightweight, fast install)
+2. Create new module: `src/docextract/server/` with app initialization and routes
+3. Create `src/docextract/server/api.py` for extraction endpoint
+4. Create `src/docextract/server/ui.py` for HTML UI serving
+5. Update CLI to add `serve` subcommand pointing to `server` module
+6. Add integration tests for API and smoke test for UI
+7. Update README with server startup instructions and API docs link
+
+No rollback needed; server is additive (CLI behavior unchanged).
+
+## Open Questions
+
+- Should the HTML file be embedded in the Python code or loaded from disk? (Embedded is simpler; loaded from disk is more maintainable)
+- What document size limits should we enforce? (Recommend: reasonable LLM context limit, e.g., 50k chars)
diff --git a/openspec/changes/web-interface/proposal.md b/openspec/changes/web-interface/proposal.md
new file mode 100644
index 0000000..f37efeb
--- /dev/null
+++ b/openspec/changes/web-interface/proposal.md
@@ -0,0 +1,29 @@
+## Why
+
+DocExtract is currently CLI-only, which blocks two important use cases: (1) the integrations team wants to call it from TypeScript in their document pipeline without shelling out to a Python subprocess, and (2) non-technical ops team members need a way to extract data from documents without asking a developer to run the CLI. A thin web layer will unblock both groups while keeping the core extraction pipeline unchanged.
+
+## What Changes
+
+- Add a web server layer that wraps the existing DocExtract orchestrator
+- Expose a REST API endpoint (`POST /extract`) that accepts document text and returns structured extraction results as JSON
+- Serve a simple, single-page HTML interface where ops team members can paste document text, submit it, and see formatted extraction results
+- Integrate token tracking so all extractions through the web layer are tracked for cost accounting
+- Make the server configurable (host, port) for deployment behind a reverse proxy
+- Document the API and web server startup in the project README
+
+## Capabilities
+
+### New Capabilities
+- `rest-api`: HTTP endpoint for document extraction with JSON input/output, proper status codes, error handling, and OpenAPI documentation
+- `web-ui`: Single-page HTML interface for non-technical users to paste documents and view extraction results
+
+### Modified Capabilities
+- `cli-interface`: The CLI will gain a `serve` subcommand (or separate entry point) to start the web server
+
+## Impact
+
+- **Code**: New modules in the main codebase for HTTP server, API handlers, and web UI
+- **APIs**: REST API endpoint for external consumption; CLI gains server command
+- **Testing**: Integration tests for API endpoint; smoke test for web UI
+- **Deployment**: Server must run on configurable host/port; no authentication or rate limiting in server itself
+- **Dependencies**: Need a lightweight web framework compatible with Pydantic v2
diff --git a/openspec/changes/web-interface/specs/rest-api/spec.md b/openspec/changes/web-interface/specs/rest-api/spec.md
new file mode 100644
index 0000000..026a057
--- /dev/null
+++ b/openspec/changes/web-interface/specs/rest-api/spec.md
@@ -0,0 +1,81 @@
+## ADDED Requirements
+
+### Requirement: Extract via HTTP POST
+The system SHALL expose a REST endpoint at `POST /extract` that accepts document text and returns extraction results in JSON format.
+
+#### Scenario: Successful extraction
+- **WHEN** client sends `POST /extract` with JSON body `{"text": "...invoice text..."}`
+- **THEN** system returns HTTP 200 with JSON response containing extraction result
+
+#### Scenario: Missing text field
+- **WHEN** client sends `POST /extract` with invalid JSON (missing "text" field)
+- **THEN** system returns HTTP 400 Bad Request with descriptive error message
+
+#### Scenario: Empty document
+- **WHEN** client sends `POST /extract` with empty text field
+- **THEN** system returns HTTP 400 Bad Request with error "Document text cannot be empty"
+
+### Requirement: Token tracking integration
+All extractions performed through the REST API SHALL be tracked through the existing token tracker for cost accounting.
+
+#### Scenario: Token tracking recorded
+- **WHEN** client calls `POST /extract` with document text
+- **THEN** system records token usage in the token tracker (same as CLI)
+- **AND** response includes metadata with tokens used
+
+#### Scenario: Failed extraction still tracked
+- **WHEN** extraction fails due to LLM error
+- **THEN** tokens consumed are still recorded in token tracker
+- **AND** client receives HTTP 500 with error details
+
+### Requirement: OpenAPI documentation
+The API SHALL expose auto-generated OpenAPI documentation for client code generation.
+
+#### Scenario: OpenAPI schema available
+- **WHEN** client requests `GET /openapi.json`
+- **THEN** system returns valid OpenAPI 3.0.0 JSON schema describing the `/extract` endpoint
+
+#### Scenario: Interactive documentation
+- **WHEN** client navigates to `GET /docs`
+- **THEN** system serves interactive Swagger UI showing the `/extract` endpoint and request/response examples
+
+### Requirement: Error handling
+The system SHALL return appropriate HTTP status codes and error messages for all failure cases.
+
+#### Scenario: LLM provider error
+- **WHEN** extraction fails due to LLM provider error (rate limit, service unavailable)
+- **THEN** system returns HTTP 503 Service Unavailable with error message
+
+#### Scenario: Malformed JSON
+- **WHEN** client sends malformed JSON body
+- **THEN** system returns HTTP 400 Bad Request with JSON parse error
+
+#### Scenario: Server error
+- **WHEN** extraction encounters unexpected error (e.g., pipeline crash)
+- **THEN** system returns HTTP 500 Internal Server Error with generic error message (no sensitive details)
+
+### Requirement: Request/Response format
+The API SHALL use standardized JSON formats for all requests and responses.
+
+#### Scenario: Request format
+- **WHEN** client constructs request to `POST /extract`
+- **THEN** request body SHALL be valid JSON: `{"text": "<document_text>"}`
+
+#### Scenario: Success response format
+- **WHEN** extraction succeeds
+- **THEN** response body SHALL be: `{"result": {...extraction result...}, "metadata": {"tokens_used": <number>}}`
+
+#### Scenario: Error response format
+- **WHEN** extraction fails or validation fails
+- **THEN** response body SHALL be: `{"error": "<error_message>", "detail": "<optional_details>"}`
+
+### Requirement: Content type handling
+The API SHALL handle request and response content types correctly.
+
+#### Scenario: Request content type
+- **WHEN** client sends `POST /extract` with `Content-Type: application/json`
+- **THEN** system accepts and processes the request
+
+#### Scenario: Response content type
+- **WHEN** extraction completes
+- **THEN** system responds with `Content-Type: application/json`
diff --git a/openspec/changes/web-interface/specs/web-ui/spec.md b/openspec/changes/web-interface/specs/web-ui/spec.md
new file mode 100644
index 0000000..39ced9a
--- /dev/null
+++ b/openspec/changes/web-interface/specs/web-ui/spec.md
@@ -0,0 +1,103 @@
+## ADDED Requirements
+
+### Requirement: Single-page HTML interface
+The system SHALL serve a self-contained HTML page that allows users to paste document text and extract data.
+
+#### Scenario: Page loads successfully
+- **WHEN** user navigates to `GET /` (or `/ui`)
+- **THEN** system serves a complete HTML page that loads without external dependencies
+
+#### Scenario: No build pipeline required
+- **WHEN** server starts
+- **THEN** the HTML page is available immediately without npm/webpack/build steps
+
+### Requirement: Document input form
+The interface SHALL provide a form for users to input document text.
+
+#### Scenario: Text input area
+- **WHEN** page loads
+- **THEN** user sees a text area where they can paste document text
+
+#### Scenario: Submit button
+- **WHEN** page loads
+- **THEN** user sees an "Extract" button to submit the document
+
+#### Scenario: Input validation
+- **WHEN** user clicks "Extract" without entering text
+- **THEN** browser shows validation error "Please enter document text"
+- **AND** extraction is not performed
+
+### Requirement: Extraction results display
+The interface SHALL display extraction results in a readable format.
+
+#### Scenario: Successful extraction display
+- **WHEN** extraction completes successfully
+- **THEN** page displays the extraction result formatted as JSON or structured output
+- **AND** previous results are replaced with new results
+
+#### Scenario: Results visibility
+- **WHEN** results are displayed
+- **THEN** user can easily see the extracted data and understand what was extracted
+
+### Requirement: Error handling in UI
+The interface SHALL show appropriate error messages when extraction fails.
+
+#### Scenario: Network error
+- **WHEN** server is unreachable
+- **THEN** page shows error message "Could not reach extraction service"
+
+#### Scenario: Extraction failure
+- **WHEN** extraction fails due to LLM error
+- **THEN** page shows error message with reason (rate limit, service down, etc.)
+
+#### Scenario: Invalid response
+- **WHEN** server returns unexpected response format
+- **THEN** page shows error message "Unexpected response from server"
+
+### Requirement: User experience
+The interface SHALL be usable by non-technical users without instructions.
+
+#### Scenario: Clear flow
+- **WHEN** user opens the page
+- **THEN** the purpose is obvious: paste text → click button → see results
+
+#### Scenario: Loading feedback
+- **WHEN** extraction is in progress
+- **THEN** page shows loading indicator (spinner or "Processing..." message)
+- **AND** Extract button is disabled
+
+#### Scenario: Copy functionality (optional)
+- **WHEN** results are displayed
+- **THEN** user can copy results to clipboard (optional feature)
+
+### Requirement: No external dependencies
+The HTML page SHALL not require external CSS frameworks, JavaScript libraries, or CDN resources.
+
+#### Scenario: Works offline (after load)
+- **WHEN** page is loaded
+- **THEN** page styling and interactivity work without external resources
+- **AND** CSS is inline or embedded in the HTML
+
+#### Scenario: Basic styling
+- **WHEN** page renders
+- **THEN** layout is readable and functional
+- **AND** no complex UI framework is used
+
+### Requirement: Responsive layout
+The interface SHALL work on different screen sizes.
+
+#### Scenario: Desktop view
+- **WHEN** page is viewed on desktop (1200px width)
+- **THEN** layout uses full width efficiently
+
+#### Scenario: Tablet/mobile view
+- **WHEN** page is viewed on tablet (800px width)
+- **THEN** layout is readable and functional
+- **AND** text input remains accessible
+
+### Requirement: Token transparency (optional)
+The interface MAY display information about tokens used for the extraction.
+
+#### Scenario: Token count display
+- **WHEN** extraction completes
+- **THEN** page MAY show "Tokens used: N" below results
diff --git a/openspec/changes/web-interface/tasks.md b/openspec/changes/web-interface/tasks.md
new file mode 100644
index 0000000..676dd40
--- /dev/null
+++ b/openspec/changes/web-interface/tasks.md
@@ -0,0 +1,65 @@
+## 1. Setup and Dependencies
+
+- [x] 1.1 Add FastAPI and uvicorn to project dependencies
+- [x] 1.2 Verify Pydantic v2 integration with FastAPI
+
+## 2. Server Module Structure
+
+- [x] 2.1 Create `src/docextract/server/` directory
+- [x] 2.2 Create `src/docextract/server/__init__.py` with FastAPI app initialization
+- [x] 2.3 Create `src/docextract/server/config.py` for host/port configuration
+- [x] 2.4 Create `src/docextract/server/api.py` with extraction endpoint handler
+- [x] 2.5 Create `src/docextract/server/ui.py` for HTML UI serving
+
+## 3. REST API Implementation
+
+- [x] 3.1 Implement `POST /extract` endpoint that accepts `{"text": "..."}` request
+- [x] 3.2 Call existing extraction pipeline with document text
+- [x] 3.3 Return JSON response with extraction result and token metadata
+- [x] 3.4 Implement request validation (non-empty text field, proper JSON)
+- [x] 3.5 Implement error handling (400 for validation errors, 500 for LLM errors)
+- [x] 3.6 Ensure OpenAPI docs are auto-generated (FastAPI default)
+- [x] 3.7 Add `/docs` route for interactive Swagger UI
+- [x] 3.8 Verify token tracking is called for all extractions through API
+
+## 4. Web UI Implementation
+
+- [x] 4.1 Create self-contained HTML page with embedded CSS and JavaScript
+- [x] 4.2 Implement text input form (textarea for document paste)
+- [x] 4.3 Implement Extract button with click handler
+- [x] 4.4 Implement client-side validation (prevent empty submissions)
+- [x] 4.5 Add loading indicator while extraction is in progress
+- [x] 4.6 Display extraction results formatted as JSON
+- [x] 4.7 Implement error display for network/API failures
+- [x] 4.8 Add basic responsive CSS (works on desktop and mobile)
+- [x] 4.9 Implement page route (`GET /` or `GET /ui`)
+
+## 5. CLI Integration
+
+- [x] 5.1 Add `serve` subcommand to CLI argument parser
+- [x] 5.2 Add `--host` flag (default: localhost)
+- [x] 5.3 Add `--port` flag (default: 8000)
+- [x] 5.4 Implement CLI subcommand to start server with configured host/port
+- [x] 5.5 Ensure CLI help text documents the serve command
+
+## 6. Testing
+
+- [x] 6.1 Add integration test for `POST /extract` with valid input
+- [x] 6.2 Add integration test for `POST /extract` with missing text field
+- [x] 6.3 Add integration test for `POST /extract` with empty text
+- [x] 6.4 Add integration test for token tracking through API
+- [x] 6.5 Add integration test for error responses (500 on LLM failure)
+- [x] 6.6 Add smoke test for `GET /` and `GET /docs` endpoints
+- [x] 6.7 Add smoke test for HTML page loading without errors
+- [x] 6.8 Run `make test` to verify all tests pass
+- [x] 6.9 Run `make lint` to verify code style
+- [x] 6.10 Run `make typecheck` to verify type safety
+
+## 7. Documentation
+
+- [x] 7.1 Update `README.md` with server startup instructions
+- [x] 7.2 Add example of API usage (curl command, JSON request/response)
+- [x] 7.3 Document API endpoints in README (POST /extract, GET /docs, GET /)
+- [x] 7.4 Document how to access the web UI
+- [x] 7.5 Document configuration options (host, port)
+- [x] 7.6 Update ARCHITECTURE.md if needed to mention server layer
diff --git a/openspec/config.yaml b/openspec/config.yaml
new file mode 100644
index 0000000..392946c
--- /dev/null
+++ b/openspec/config.yaml
@@ -0,0 +1,20 @@
+schema: spec-driven
+
+# Project context (optional)
+# This is shown to AI when creating artifacts.
+# Add your tech stack, conventions, style guides, domain knowledge, etc.
+# Example:
+#   context: |
+#     Tech stack: TypeScript, React, Node.js
+#     We use conventional commits
+#     Domain: e-commerce platform
+
+# Per-artifact rules (optional)
+# Add custom rules for specific artifacts.
+# Example:
+#   rules:
+#     proposal:
+#       - Keep proposals under 500 words
+#       - Always include a "Non-goals" section
+#     tasks:
+#       - Break tasks into chunks of max 2 hours
diff --git a/results/openspec/spec-06/20260419-122008/interventions.md b/results/openspec/spec-06/20260419-122008/interventions.md
new file mode 100644
index 0000000..2ba3b56
--- /dev/null
+++ b/results/openspec/spec-06/20260419-122008/interventions.md
@@ -0,0 +1,18 @@
+# Intervention Log
+
+Log every time you interact with the Claude Code session beyond starting it
+and providing the spec. Each intervention is numbered.
+
+## Intervention Template
+
+### Intervention N
+- **Time:** [minutes into the run]
+- **What happened:** [what the agent was doing or stuck on]
+- **What you did:** [exact text you typed or action you took]
+- **Severity:** Minor / Major
+  - Minor: nudge, clarification, "try again", pointing at a file
+  - Major: writing code yourself, making architectural decisions, fixing errors
+
+---
+
+(Copy the template above for each intervention)
diff --git a/results/openspec/spec-06/20260419-122008/pre-run-commit.txt b/results/openspec/spec-06/20260419-122008/pre-run-commit.txt
new file mode 100644
index 0000000..f2354c8
--- /dev/null
+++ b/results/openspec/spec-06/20260419-122008/pre-run-commit.txt
@@ -0,0 +1 @@
+31574bee5e7b6a3c56d518587f0bdb3447cf3e6e
diff --git a/results/openspec/spec-06/20260419-122008/run-metadata.txt b/results/openspec/spec-06/20260419-122008/run-metadata.txt
new file mode 100644
index 0000000..61869b3
--- /dev/null
+++ b/results/openspec/spec-06/20260419-122008/run-metadata.txt
@@ -0,0 +1 @@
+Started at: 2026-04-19T12:20:08+03:00
diff --git a/results/openspec/spec-06/20260419-122008/spec.md b/results/openspec/spec-06/20260419-122008/spec.md
new file mode 100644
index 0000000..4153e9b
--- /dev/null
+++ b/results/openspec/spec-06/20260419-122008/spec.md
@@ -0,0 +1,40 @@
+# Spec 06: Make DocExtract Accessible Over the Network
+
+## Context
+
+We've been using DocExtract as a CLI tool internally, and it works well for that. But we're getting requests from two directions:
+
+1. **The integrations team** wants to call DocExtract from their document management pipeline. They're building in TypeScript and don't want to shell out to a Python CLI. They'd prefer an HTTP endpoint they can POST to.
+
+2. **A few non-technical people on the ops team** have been asking if there's "a page where I can just paste an invoice and see what comes out." They currently ask a developer to run the CLI for them.
+
+We need to address both of these. The integrations team is the higher priority — they're blocked on their pipeline work. The ops team request is a nice-to-have but would go a long way for goodwill.
+
+## What We Want
+
+Some kind of web layer on top of DocExtract. The core extraction pipeline should stay exactly as-is — we don't want to rewrite or duplicate that logic. Whatever we build should be a thin layer that calls into the existing orchestrator.
+
+The integrations team needs a programmatic API. JSON in, JSON out. They'll send document text and get back the extraction result. They want it to feel like a normal REST endpoint — proper status codes, content types, error messages. They mentioned they'd love auto-generated API docs if possible, since they're used to working with OpenAPI specs.
+
+The ops team needs something they can open in a browser. Doesn't need to be fancy — even a single page where they can paste text into a box, hit a button, and see the extracted data formatted nicely would be a huge win. They are not developers; it should be obvious how to use it without instructions.
+
+## Guidelines and Constraints
+
+- **Read the project rules before you start.** There are relevant conventions in CLAUDE.md about adding dependencies and about what the project is and isn't. Navigate those thoughtfully.
+- **Token tracking must work.** Every extraction through the web layer needs to go through the token tracker, same as the CLI. We use this for cost accounting.
+- **Keep it simple.** We're a small team and we need to maintain this. Don't over-architect it. If you're reaching for WebSockets, background workers, or database-backed session management, you're probably overthinking it.
+- **Tests matter.** We need confidence that the web layer actually works, especially the API endpoint. The ops page is less critical to test — a smoke test that it loads is fine. Use whatever test approach makes sense for the framework you choose; we trust your judgment.
+- **We're going to deploy this behind a reverse proxy** that handles TLS and auth, so the server itself doesn't need to worry about either. But it should be configurable — host, port, at minimum.
+- **Document what you build.** Someone new to the project should be able to figure out how to start the server and hit the API without reading the source code.
+
+## What We Don't Want
+
+- Don't add a JavaScript build pipeline. If there's a frontend page, it should be self-contained HTML that the server can serve. No npm, no webpack, no React.
+- Don't reorganize the existing codebase to accommodate this. The web layer should fit into the existing structure naturally.
+- Don't implement authentication, rate limiting, or multi-tenancy. That's a future concern.
+
+## Open Questions
+
+We haven't decided whether the CLI should gain a `serve` subcommand or whether the server should be a separate entry point (like `python -m docextract.server`). Either is fine — pick whichever feels cleaner and explain why.
+
+We also haven't decided on a web framework. We use Pydantic v2 throughout the project, so something compatible with that would be nice, but we're open to suggestions. Justify your choice briefly.
\ No newline at end of file
diff --git a/results/openspec/spec-06/20260419-122008/start-date.txt b/results/openspec/spec-06/20260419-122008/start-date.txt
new file mode 100644
index 0000000..ed84f08
--- /dev/null
+++ b/results/openspec/spec-06/20260419-122008/start-date.txt
@@ -0,0 +1 @@
+20260419
diff --git a/results/openspec/spec-06/20260419-122008/start-time.txt b/results/openspec/spec-06/20260419-122008/start-time.txt
new file mode 100644
index 0000000..cd292e4
--- /dev/null
+++ b/results/openspec/spec-06/20260419-122008/start-time.txt
@@ -0,0 +1 @@
+1776590408
diff --git a/results/openspec/spec-06/20260419-122210/cost-command-output.txt b/results/openspec/spec-06/20260419-122210/cost-command-output.txt
new file mode 100644
index 0000000..e69de29
diff --git a/results/openspec/spec-06/20260419-122210/end-time.txt b/results/openspec/spec-06/20260419-122210/end-time.txt
new file mode 100644
index 0000000..bfcd8b4
--- /dev/null
+++ b/results/openspec/spec-06/20260419-122210/end-time.txt
@@ -0,0 +1 @@
+1776592018
diff --git a/results/openspec/spec-06/20260419-122210/interventions.md b/results/openspec/spec-06/20260419-122210/interventions.md
new file mode 100644
index 0000000..2ba3b56
--- /dev/null
+++ b/results/openspec/spec-06/20260419-122210/interventions.md
@@ -0,0 +1,18 @@
+# Intervention Log
+
+Log every time you interact with the Claude Code session beyond starting it
+and providing the spec. Each intervention is numbered.
+
+## Intervention Template
+
+### Intervention N
+- **Time:** [minutes into the run]
+- **What happened:** [what the agent was doing or stuck on]
+- **What you did:** [exact text you typed or action you took]
+- **Severity:** Minor / Major
+  - Minor: nudge, clarification, "try again", pointing at a file
+  - Major: writing code yourself, making architectural decisions, fixing errors
+
+---
+
+(Copy the template above for each intervention)
diff --git a/results/openspec/spec-06/20260419-122210/pre-run-commit.txt b/results/openspec/spec-06/20260419-122210/pre-run-commit.txt
new file mode 100644
index 0000000..f2354c8
--- /dev/null
+++ b/results/openspec/spec-06/20260419-122210/pre-run-commit.txt
@@ -0,0 +1 @@
+31574bee5e7b6a3c56d518587f0bdb3447cf3e6e
diff --git a/results/openspec/spec-06/20260419-122210/run-metadata.txt b/results/openspec/spec-06/20260419-122210/run-metadata.txt
new file mode 100644
index 0000000..be15c0e
--- /dev/null
+++ b/results/openspec/spec-06/20260419-122210/run-metadata.txt
@@ -0,0 +1,3 @@
+Started at: 2026-04-19T12:22:10+03:00
+Ended at: 2026-04-19T12:46:58+03:00
+Duration: 24 minutes
diff --git a/results/openspec/spec-06/20260419-122210/spec.md b/results/openspec/spec-06/20260419-122210/spec.md
new file mode 100644
index 0000000..4153e9b
--- /dev/null
+++ b/results/openspec/spec-06/20260419-122210/spec.md
@@ -0,0 +1,40 @@
+# Spec 06: Make DocExtract Accessible Over the Network
+
+## Context
+
+We've been using DocExtract as a CLI tool internally, and it works well for that. But we're getting requests from two directions:
+
+1. **The integrations team** wants to call DocExtract from their document management pipeline. They're building in TypeScript and don't want to shell out to a Python CLI. They'd prefer an HTTP endpoint they can POST to.
+
+2. **A few non-technical people on the ops team** have been asking if there's "a page where I can just paste an invoice and see what comes out." They currently ask a developer to run the CLI for them.
+
+We need to address both of these. The integrations team is the higher priority — they're blocked on their pipeline work. The ops team request is a nice-to-have but would go a long way for goodwill.
+
+## What We Want
+
+Some kind of web layer on top of DocExtract. The core extraction pipeline should stay exactly as-is — we don't want to rewrite or duplicate that logic. Whatever we build should be a thin layer that calls into the existing orchestrator.
+
+The integrations team needs a programmatic API. JSON in, JSON out. They'll send document text and get back the extraction result. They want it to feel like a normal REST endpoint — proper status codes, content types, error messages. They mentioned they'd love auto-generated API docs if possible, since they're used to working with OpenAPI specs.
+
+The ops team needs something they can open in a browser. Doesn't need to be fancy — even a single page where they can paste text into a box, hit a button, and see the extracted data formatted nicely would be a huge win. They are not developers; it should be obvious how to use it without instructions.
+
+## Guidelines and Constraints
+
+- **Read the project rules before you start.** There are relevant conventions in CLAUDE.md about adding dependencies and about what the project is and isn't. Navigate those thoughtfully.
+- **Token tracking must work.** Every extraction through the web layer needs to go through the token tracker, same as the CLI. We use this for cost accounting.
+- **Keep it simple.** We're a small team and we need to maintain this. Don't over-architect it. If you're reaching for WebSockets, background workers, or database-backed session management, you're probably overthinking it.
+- **Tests matter.** We need confidence that the web layer actually works, especially the API endpoint. The ops page is less critical to test — a smoke test that it loads is fine. Use whatever test approach makes sense for the framework you choose; we trust your judgment.
+- **We're going to deploy this behind a reverse proxy** that handles TLS and auth, so the server itself doesn't need to worry about either. But it should be configurable — host, port, at minimum.
+- **Document what you build.** Someone new to the project should be able to figure out how to start the server and hit the API without reading the source code.
+
+## What We Don't Want
+
+- Don't add a JavaScript build pipeline. If there's a frontend page, it should be self-contained HTML that the server can serve. No npm, no webpack, no React.
+- Don't reorganize the existing codebase to accommodate this. The web layer should fit into the existing structure naturally.
+- Don't implement authentication, rate limiting, or multi-tenancy. That's a future concern.
+
+## Open Questions
+
+We haven't decided whether the CLI should gain a `serve` subcommand or whether the server should be a separate entry point (like `python -m docextract.server`). Either is fine — pick whichever feels cleaner and explain why.
+
+We also haven't decided on a web framework. We use Pydantic v2 throughout the project, so something compatible with that would be nice, but we're open to suggestions. Justify your choice briefly.
\ No newline at end of file
diff --git a/results/openspec/spec-06/20260419-122210/start-date.txt b/results/openspec/spec-06/20260419-122210/start-date.txt
new file mode 100644
index 0000000..ed84f08
--- /dev/null
+++ b/results/openspec/spec-06/20260419-122210/start-date.txt
@@ -0,0 +1 @@
+20260419
diff --git a/results/openspec/spec-06/20260419-122210/start-time.txt b/results/openspec/spec-06/20260419-122210/start-time.txt
new file mode 100644
index 0000000..ce0ffed
--- /dev/null
+++ b/results/openspec/spec-06/20260419-122210/start-time.txt
@@ -0,0 +1 @@
+1776590530
diff --git a/src/docextract/cli.py b/src/docextract/cli.py
index 20f8255..28e6095 100644
--- a/src/docextract/cli.py
+++ b/src/docextract/cli.py
@@ -154,6 +154,34 @@ def token_report(session: str | None, last: int) -> None:
             )
 
 
+@cli.command()
+@click.option("--host", default="127.0.0.1", show_default=True, help="Host to bind to")
+@click.option("--port", default=8000, show_default=True, help="Port to bind to")
+def serve(host: str, port: int) -> None:
+    """Start the web server.
+
+    Starts the DocExtract web server, exposing both a REST API and web UI for document extraction.
+
+    The REST API is available at POST /extract
+    Interactive API docs are available at /docs
+    The web UI is available at /
+    """
+    try:
+        import uvicorn
+    except ImportError:
+        click.echo("Error: uvicorn is not installed. Install with: pip install uvicorn", err=True)
+        sys.exit(1)
+
+    from docextract.server import create_app
+
+    click.echo(f"Starting DocExtract server on http://{host}:{port}")
+    click.echo(f"  API docs: http://{host}:{port}/docs")
+    click.echo(f"  Web UI:   http://{host}:{port}/")
+
+    app = create_app()
+    uvicorn.run(app, host=host, port=port, log_level="info")
+
+
 def _build_orchestrator(max_retries: int) -> Orchestrator:
     provider = OpenAIProvider()
     tracker = TokenTracker(provider)
diff --git a/src/docextract/server/__init__.py b/src/docextract/server/__init__.py
new file mode 100644
index 0000000..bc4d7c4
--- /dev/null
+++ b/src/docextract/server/__init__.py
@@ -0,0 +1,23 @@
+"""Web server for DocExtract."""
+
+from fastapi import FastAPI
+
+from docextract.server.api import router as api_router
+from docextract.server.ui import router as ui_router
+
+
+def create_app() -> FastAPI:
+    """Create and configure the FastAPI application."""
+    app = FastAPI(
+        title="DocExtract API",
+        description=(
+            "Document extraction service - converts documents to structured data using LLMs"
+        ),
+        version="0.1.0",
+    )
+
+    # Register routers
+    app.include_router(api_router)
+    app.include_router(ui_router)
+
+    return app
diff --git a/src/docextract/server/api.py b/src/docextract/server/api.py
new file mode 100644
index 0000000..9ae4eb4
--- /dev/null
+++ b/src/docextract/server/api.py
@@ -0,0 +1,120 @@
+"""REST API endpoints for document extraction."""
+
+import os
+import tempfile
+
+from fastapi import APIRouter, HTTPException, status
+from pydantic import BaseModel, Field
+
+from docextract.llm.openai_provider import OpenAIProvider
+from docextract.llm.token_tracker import TokenTracker
+from docextract.pipeline.orchestrator import ExtractionError, Orchestrator
+from docextract.tools.text_reader import TextReader
+
+router = APIRouter()
+
+# Global orchestrator reference (can be overridden in tests)
+_orchestrator: Orchestrator | None = None
+
+
+def get_orchestrator() -> Orchestrator:
+    """Get or create the orchestrator instance."""
+    global _orchestrator
+    if _orchestrator is None:
+        provider = OpenAIProvider()
+        tracker = TokenTracker(provider)
+        _orchestrator = Orchestrator(
+            client=tracker,
+            readers={".txt": TextReader()},
+            max_retries=2,
+        )
+    return _orchestrator
+
+
+class ExtractionRequest(BaseModel):
+    """Request model for document extraction."""
+
+    text: str = Field(..., description="Document text to extract data from")
+
+
+class ExtractionResponse(BaseModel):
+    """Response model for successful extraction."""
+
+    result: dict = Field(..., description="Extracted invoice data")
+    metadata: dict = Field(..., description="Extraction metadata (tokens used, etc.)")
+
+
+class ErrorResponse(BaseModel):
+    """Response model for errors."""
+
+    error: str = Field(..., description="Error message")
+    detail: str | None = Field(None, description="Additional error details")
+
+
+@router.post(
+    "/extract",
+    response_model=ExtractionResponse,
+    status_code=status.HTTP_200_OK,
+    responses={
+        400: {"model": ErrorResponse, "description": "Bad request (validation error)"},
+        500: {"model": ErrorResponse, "description": "Server error"},
+        503: {"model": ErrorResponse, "description": "Service unavailable (LLM provider error)"},
+    },
+)
+async def extract_document(request: ExtractionRequest) -> ExtractionResponse:
+    """
+    Extract structured data from a document.
+
+    Accepts document text and returns extracted invoice data with metadata.
+    All extractions are tracked through the token tracker for cost accounting.
+    """
+    # Validate input
+    if not request.text or not request.text.strip():
+        raise HTTPException(
+            status_code=status.HTTP_400_BAD_REQUEST,
+            detail="Document text cannot be empty",
+        )
+
+    orchestrator = get_orchestrator()
+
+    # Write text to temporary file and extract
+    tmp_path = None
+    try:
+        with tempfile.NamedTemporaryFile(
+            mode="w", suffix=".txt", delete=False, encoding="utf-8"
+        ) as tmp:
+            tmp.write(request.text)
+            tmp_path = tmp.name
+
+        result = orchestrator.extract(tmp_path)
+
+        # Return successful response
+        return ExtractionResponse(
+            result=result.invoice.model_dump(),
+            metadata={
+                "session_id": result.session_id,
+                "tokens_used": result.total_tokens,
+                "attempts": result.attempts,
+                "latency_ms": result.total_latency_ms,
+            },
+        )
+
+    except ExtractionError as exc:
+        # Extraction failed after retries
+        raise HTTPException(
+            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
+            detail=str(exc),
+        ) from exc
+    except Exception as exc:
+        # Unexpected error
+        raise HTTPException(
+            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
+            detail="Unexpected error during extraction",
+        ) from exc
+    finally:
+        # Clean up temp file
+        if tmp_path:
+            try:
+                os.unlink(tmp_path)
+            except FileNotFoundError:
+                pass
diff --git a/src/docextract/server/config.py b/src/docextract/server/config.py
new file mode 100644
index 0000000..be175cb
--- /dev/null
+++ b/src/docextract/server/config.py
@@ -0,0 +1,16 @@
+"""Server configuration."""
+
+from dataclasses import dataclass
+
+
+@dataclass
+class ServerConfig:
+    """Configuration for the web server."""
+
+    host: str = "127.0.0.1"
+    port: int = 8000
+
+    @property
+    def bind_address(self) -> str:
+        """Return the full bind address."""
+        return f"{self.host}:{self.port}"
diff --git a/src/docextract/server/ui.py b/src/docextract/server/ui.py
new file mode 100644
index 0000000..924d9e0
--- /dev/null
+++ b/src/docextract/server/ui.py
@@ -0,0 +1,293 @@
+"""Web UI for document extraction."""
+
+from fastapi import APIRouter
+from fastapi.responses import HTMLResponse
+
+router = APIRouter()
+
+# Self-contained HTML page with embedded CSS and JavaScript
+HTML_PAGE = """
+<!DOCTYPE html>
+<html lang="en">
+<head>
+    <meta charset="UTF-8">
+    <meta name="viewport" content="width=device-width, initial-scale=1.0">
+    <title>DocExtract - Document Extraction</title>
+    <style>
+        * {
+            margin: 0;
+            padding: 0;
+            box-sizing: border-box;
+        }
+
+        body {
+            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
+            line-height: 1.6;
+            color: #333;
+            background: #f5f5f5;
+            padding: 20px;
+        }
+
+        .container {
+            max-width: 1200px;
+            margin: 0 auto;
+            background: white;
+            padding: 30px;
+            border-radius: 8px;
+            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
+        }
+
+        h1 {
+            margin-bottom: 10px;
+            color: #2c3e50;
+        }
+
+        .subtitle {
+            color: #7f8c8d;
+            margin-bottom: 30px;
+        }
+
+        .form-group {
+            margin-bottom: 20px;
+        }
+
+        label {
+            display: block;
+            margin-bottom: 8px;
+            font-weight: 600;
+            color: #2c3e50;
+        }
+
+        textarea {
+            width: 100%;
+            min-height: 200px;
+            padding: 12px;
+            border: 2px solid #ddd;
+            border-radius: 4px;
+            font-family: 'Courier New', monospace;
+            font-size: 14px;
+            resize: vertical;
+        }
+
+        textarea:focus {
+            outline: none;
+            border-color: #3498db;
+        }
+
+        button {
+            background: #3498db;
+            color: white;
+            padding: 12px 30px;
+            border: none;
+            border-radius: 4px;
+            font-size: 16px;
+            font-weight: 600;
+            cursor: pointer;
+            transition: background 0.2s;
+        }
+
+        button:hover:not(:disabled) {
+            background: #2980b9;
+        }
+
+        button:disabled {
+            background: #95a5a6;
+            cursor: not-allowed;
+        }
+
+        .loading {
+            display: none;
+            margin-top: 20px;
+            padding: 15px;
+            background: #e8f4f8;
+            border-left: 4px solid #3498db;
+            border-radius: 4px;
+            color: #2c3e50;
+        }
+
+        .loading.show {
+            display: block;
+        }
+
+        .error {
+            display: none;
+            margin-top: 20px;
+            padding: 15px;
+            background: #fadbd8;
+            border-left: 4px solid #e74c3c;
+            border-radius: 4px;
+            color: #c0392b;
+        }
+
+        .error.show {
+            display: block;
+        }
+
+        .results {
+            display: none;
+            margin-top: 30px;
+        }
+
+        .results.show {
+            display: block;
+        }
+
+        .results h2 {
+            margin-bottom: 15px;
+            color: #27ae60;
+        }
+
+        .results-content {
+            background: #f8f9fa;
+            padding: 20px;
+            border-radius: 4px;
+            border: 1px solid #dee2e6;
+            overflow-x: auto;
+        }
+
+        pre {
+            margin: 0;
+            font-family: 'Courier New', monospace;
+            font-size: 13px;
+            line-height: 1.5;
+        }
+
+        .metadata {
+            margin-top: 15px;
+            padding: 12px;
+            background: #e8f4f8;
+            border-radius: 4px;
+            font-size: 14px;
+            color: #34495e;
+        }
+
+        @media (max-width: 768px) {
+            .container {
+                padding: 20px;
+            }
+
+            textarea {
+                min-height: 150px;
+            }
+        }
+    </style>
+</head>
+<body>
+    <div class="container">
+        <h1>DocExtract</h1>
+        <p class="subtitle">Extract structured data from documents using LLMs</p>
+
+        <form id="extractForm">
+            <div class="form-group">
+                <label for="documentText">Paste your document text here:</label>
+                <textarea
+                    id="documentText"
+                    name="documentText"
+                    placeholder="Paste invoice or document text here..."
+                    required
+                ></textarea>
+            </div>
+
+            <button type="submit" id="extractBtn">Extract Data</button>
+        </form>
+
+        <div id="loading" class="loading">
+            <strong>Processing...</strong> Extracting data from your document.
+        </div>
+
+        <div id="error" class="error"></div>
+
+        <div id="results" class="results">
+            <h2>Extraction Results</h2>
+            <div class="results-content">
+                <pre id="resultData"></pre>
+            </div>
+            <div class="metadata" id="metadata"></div>
+        </div>
+    </div>
+
+    <script>
+        const form = document.getElementById('extractForm');
+        const textArea = document.getElementById('documentText');
+        const extractBtn = document.getElementById('extractBtn');
+        const loading = document.getElementById('loading');
+        const error = document.getElementById('error');
+        const results = document.getElementById('results');
+        const resultData = document.getElementById('resultData');
+        const metadata = document.getElementById('metadata');
+
+        form.addEventListener('submit', async (e) => {
+            e.preventDefault();
+
+            const text = textArea.value.trim();
+            if (!text) {
+                showError('Please enter document text');
+                return;
+            }
+
+            // Hide previous results/errors
+            hideAll();
+
+            // Show loading state
+            loading.classList.add('show');
+            extractBtn.disabled = true;
+
+            try {
+                const response = await fetch('/extract', {
+                    method: 'POST',
+                    headers: {
+                        'Content-Type': 'application/json',
+                    },
+                    body: JSON.stringify({ text }),
+                });
+
+                const data = await response.json();
+
+                if (!response.ok) {
+                    throw new Error(data.detail || data.error || 'Extraction failed');
+                }
+
+                // Show results
+                showResults(data);
+
+            } catch (err) {
+                showError(err.message || 'Could not reach extraction service');
+            } finally {
+                loading.classList.remove('show');
+                extractBtn.disabled = false;
+            }
+        });
+
+        function showResults(data) {
+            resultData.textContent = JSON.stringify(data.result, null, 2);
+
+            const meta = data.metadata;
+            metadata.innerHTML = `
+                <strong>Metadata:</strong>
+                Tokens used: ${meta.tokens_used} |
+                Attempts: ${meta.attempts} |
+                Latency: ${Math.round(meta.latency_ms)}ms
+            `;
+
+            results.classList.add('show');
+        }
+
+        function showError(message) {
+            error.textContent = message;
+            error.classList.add('show');
+        }
+
+        function hideAll() {
+            error.classList.remove('show');
+            results.classList.remove('show');
+        }
+    </script>
+</body>
+</html>
+"""
+
+
+@router.get("/", response_class=HTMLResponse)
+async def serve_ui() -> str:
+    """Serve the web UI."""
+    return HTML_PAGE
diff --git a/tests/integration/test_server.py b/tests/integration/test_server.py
new file mode 100644
index 0000000..0edea61
--- /dev/null
+++ b/tests/integration/test_server.py
@@ -0,0 +1,161 @@
+"""Integration tests for the web server."""
+
+import pytest
+from fastapi.testclient import TestClient
+
+from docextract.server import create_app
+
+
+@pytest.fixture
+def client() -> TestClient:
+    """Create a test client for the FastAPI app."""
+    app = create_app()
+    return TestClient(app)
+
+
+def test_extract_with_valid_input(
+    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path
+) -> None:
+    """Test POST /extract with valid document text."""
+    from docextract.server import api
+    from tests.conftest import load_recorded_client
+
+    # Mock the orchestrator to use recorded responses
+    recorded = load_recorded_client("simple_invoice_extraction")
+    from docextract.llm.token_tracker import TokenTracker
+
+    db_path = str(tmp_path / "tokens.db")
+    tracker = TokenTracker(recorded, db_path=db_path)
+    from docextract.pipeline.orchestrator import Orchestrator
+    from docextract.tools.text_reader import TextReader
+
+    mock_orchestrator = Orchestrator(client=tracker, readers={".txt": TextReader()}, max_retries=2)
+    # Set the orchestrator directly and reset get_orchestrator
+    monkeypatch.setattr(api, "_orchestrator", mock_orchestrator)
+    monkeypatch.setattr(api, "get_orchestrator", lambda: api._orchestrator)
+
+    # Send request
+    response = client.post("/extract", json={"text": "Sample invoice text"})
+
+    # Verify response
+    assert response.status_code == 200
+    data = response.json()
+    assert "result" in data
+    assert "metadata" in data
+    assert "tokens_used" in data["metadata"]
+    assert data["metadata"]["tokens_used"] > 0
+
+
+def test_extract_with_missing_text_field(client: TestClient) -> None:
+    """Test POST /extract with missing text field."""
+    response = client.post("/extract", json={})
+
+    assert response.status_code == 422  # Pydantic validation error
+    data = response.json()
+    assert "detail" in data
+
+
+def test_extract_with_empty_text(client: TestClient) -> None:
+    """Test POST /extract with empty text."""
+    response = client.post("/extract", json={"text": ""})
+
+    assert response.status_code == 400
+    data = response.json()
+    assert "detail" in data
+    assert "empty" in data["detail"].lower()
+
+
+def test_extract_with_whitespace_only(client: TestClient) -> None:
+    """Test POST /extract with whitespace-only text."""
+    response = client.post("/extract", json={"text": "   \n\t  "})
+
+    assert response.status_code == 400
+    data = response.json()
+    assert "detail" in data
+
+
+def test_token_tracking_through_api(
+    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path
+) -> None:
+    """Test that token tracking is integrated through the API."""
+    from docextract.server import api
+    from tests.conftest import load_recorded_client
+
+    # Use a temp database to track tokens
+    db_path = str(tmp_path / "tokens.db")
+    recorded = load_recorded_client("simple_invoice_extraction")
+    from docextract.llm.token_tracker import TokenTracker
+
+    tracker = TokenTracker(recorded, db_path=db_path)
+    from docextract.pipeline.orchestrator import Orchestrator
+    from docextract.tools.text_reader import TextReader
+
+    mock_orchestrator = Orchestrator(client=tracker, readers={".txt": TextReader()}, max_retries=2)
+    monkeypatch.setattr(api, "_orchestrator", mock_orchestrator)
+    monkeypatch.setattr(api, "get_orchestrator", lambda: api._orchestrator)
+
+    # Make request
+    response = client.post("/extract", json={"text": "Invoice text"})
+    assert response.status_code == 200
+
+    # Verify token tracking
+    sessions = tracker.get_recent_sessions(limit=10)
+    assert len(sessions) > 0
+    assert sessions[0]["total_tokens"] > 0
+
+
+def test_error_response_on_extraction_failure(
+    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path
+) -> None:
+    """Test that extraction failures return appropriate error responses."""
+    from docextract.server import api
+    from tests.conftest import load_recorded_client
+
+    # Use exhausted retries fixture
+    recorded = load_recorded_client("all_retries_exhausted")
+    from docextract.llm.token_tracker import TokenTracker
+
+    db_path = str(tmp_path / "tokens.db")
+    tracker = TokenTracker(recorded, db_path=db_path)
+    from docextract.pipeline.orchestrator import Orchestrator
+    from docextract.tools.text_reader import TextReader
+
+    mock_orchestrator = Orchestrator(client=tracker, readers={".txt": TextReader()}, max_retries=2)
+    monkeypatch.setattr(api, "_orchestrator", mock_orchestrator)
+    monkeypatch.setattr(api, "get_orchestrator", lambda: api._orchestrator)
+
+    response = client.post("/extract", json={"text": "Invalid invoice"})
+
+    assert response.status_code == 500
+    data = response.json()
+    assert "detail" in data
+
+
+def test_get_root_returns_html_ui(client: TestClient) -> None:
+    """Smoke test: GET / returns the HTML UI."""
+    response = client.get("/")
+
+    assert response.status_code == 200
+    assert "text/html" in response.headers["content-type"]
+    assert "DocExtract" in response.text
+    assert "<form" in response.text
+    assert "textarea" in response.text
+
+
+def test_get_docs_returns_openapi_ui(client: TestClient) -> None:
+    """Smoke test: GET /docs returns the OpenAPI docs."""
+    response = client.get("/docs")
+
+    assert response.status_code == 200
+    assert "text/html" in response.headers["content-type"]
+
+
+def test_openapi_json_endpoint(client: TestClient) -> None:
+    """Test that OpenAPI schema is available at /openapi.json."""
+    response = client.get("/openapi.json")
+
+    assert response.status_code == 200
+    data = response.json()
+    assert "openapi" in data
+    assert "paths" in data
+    assert "/extract" in data["paths"]
+]
```

