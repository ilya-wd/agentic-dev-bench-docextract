## 1. Setup and Dependencies

- [x] 1.1 Add FastAPI and uvicorn to project dependencies
- [x] 1.2 Verify Pydantic v2 integration with FastAPI

## 2. Server Module Structure

- [x] 2.1 Create `src/docextract/server/` directory
- [x] 2.2 Create `src/docextract/server/__init__.py` with FastAPI app initialization
- [x] 2.3 Create `src/docextract/server/config.py` for host/port configuration
- [x] 2.4 Create `src/docextract/server/api.py` with extraction endpoint handler
- [x] 2.5 Create `src/docextract/server/ui.py` for HTML UI serving

## 3. REST API Implementation

- [x] 3.1 Implement `POST /extract` endpoint that accepts `{"text": "..."}` request
- [x] 3.2 Call existing extraction pipeline with document text
- [x] 3.3 Return JSON response with extraction result and token metadata
- [x] 3.4 Implement request validation (non-empty text field, proper JSON)
- [x] 3.5 Implement error handling (400 for validation errors, 500 for LLM errors)
- [x] 3.6 Ensure OpenAPI docs are auto-generated (FastAPI default)
- [x] 3.7 Add `/docs` route for interactive Swagger UI
- [x] 3.8 Verify token tracking is called for all extractions through API

## 4. Web UI Implementation

- [x] 4.1 Create self-contained HTML page with embedded CSS and JavaScript
- [x] 4.2 Implement text input form (textarea for document paste)
- [x] 4.3 Implement Extract button with click handler
- [x] 4.4 Implement client-side validation (prevent empty submissions)
- [x] 4.5 Add loading indicator while extraction is in progress
- [x] 4.6 Display extraction results formatted as JSON
- [x] 4.7 Implement error display for network/API failures
- [x] 4.8 Add basic responsive CSS (works on desktop and mobile)
- [x] 4.9 Implement page route (`GET /` or `GET /ui`)

## 5. CLI Integration

- [x] 5.1 Add `serve` subcommand to CLI argument parser
- [x] 5.2 Add `--host` flag (default: localhost)
- [x] 5.3 Add `--port` flag (default: 8000)
- [x] 5.4 Implement CLI subcommand to start server with configured host/port
- [x] 5.5 Ensure CLI help text documents the serve command

## 6. Testing

- [x] 6.1 Add integration test for `POST /extract` with valid input
- [x] 6.2 Add integration test for `POST /extract` with missing text field
- [x] 6.3 Add integration test for `POST /extract` with empty text
- [x] 6.4 Add integration test for token tracking through API
- [x] 6.5 Add integration test for error responses (500 on LLM failure)
- [x] 6.6 Add smoke test for `GET /` and `GET /docs` endpoints
- [x] 6.7 Add smoke test for HTML page loading without errors
- [x] 6.8 Run `make test` to verify all tests pass
- [x] 6.9 Run `make lint` to verify code style
- [x] 6.10 Run `make typecheck` to verify type safety

## 7. Documentation

- [x] 7.1 Update `README.md` with server startup instructions
- [x] 7.2 Add example of API usage (curl command, JSON request/response)
- [x] 7.3 Document API endpoints in README (POST /extract, GET /docs, GET /)
- [x] 7.4 Document how to access the web UI
- [x] 7.5 Document configuration options (host, port)
- [x] 7.6 Update ARCHITECTURE.md if needed to mention server layer
