## Why

DocExtract is currently CLI-only, which blocks two important use cases: (1) the integrations team wants to call it from TypeScript in their document pipeline without shelling out to a Python subprocess, and (2) non-technical ops team members need a way to extract data from documents without asking a developer to run the CLI. A thin web layer will unblock both groups while keeping the core extraction pipeline unchanged.

## What Changes

- Add a web server layer that wraps the existing DocExtract orchestrator
- Expose a REST API endpoint (`POST /extract`) that accepts document text and returns structured extraction results as JSON
- Serve a simple, single-page HTML interface where ops team members can paste document text, submit it, and see formatted extraction results
- Integrate token tracking so all extractions through the web layer are tracked for cost accounting
- Make the server configurable (host, port) for deployment behind a reverse proxy
- Document the API and web server startup in the project README

## Capabilities

### New Capabilities
- `rest-api`: HTTP endpoint for document extraction with JSON input/output, proper status codes, error handling, and OpenAPI documentation
- `web-ui`: Single-page HTML interface for non-technical users to paste documents and view extraction results

### Modified Capabilities
- `cli-interface`: The CLI will gain a `serve` subcommand (or separate entry point) to start the web server

## Impact

- **Code**: New modules in the main codebase for HTTP server, API handlers, and web UI
- **APIs**: REST API endpoint for external consumption; CLI gains server command
- **Testing**: Integration tests for API endpoint; smoke test for web UI
- **Deployment**: Server must run on configurable host/port; no authentication or rate limiting in server itself
- **Dependencies**: Need a lightweight web framework compatible with Pydantic v2
