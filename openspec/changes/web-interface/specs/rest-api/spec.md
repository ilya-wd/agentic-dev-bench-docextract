## ADDED Requirements

### Requirement: Extract via HTTP POST
The system SHALL expose a REST endpoint at `POST /extract` that accepts document text and returns extraction results in JSON format.

#### Scenario: Successful extraction
- **WHEN** client sends `POST /extract` with JSON body `{"text": "...invoice text..."}`
- **THEN** system returns HTTP 200 with JSON response containing extraction result

#### Scenario: Missing text field
- **WHEN** client sends `POST /extract` with invalid JSON (missing "text" field)
- **THEN** system returns HTTP 400 Bad Request with descriptive error message

#### Scenario: Empty document
- **WHEN** client sends `POST /extract` with empty text field
- **THEN** system returns HTTP 400 Bad Request with error "Document text cannot be empty"

### Requirement: Token tracking integration
All extractions performed through the REST API SHALL be tracked through the existing token tracker for cost accounting.

#### Scenario: Token tracking recorded
- **WHEN** client calls `POST /extract` with document text
- **THEN** system records token usage in the token tracker (same as CLI)
- **AND** response includes metadata with tokens used

#### Scenario: Failed extraction still tracked
- **WHEN** extraction fails due to LLM error
- **THEN** tokens consumed are still recorded in token tracker
- **AND** client receives HTTP 500 with error details

### Requirement: OpenAPI documentation
The API SHALL expose auto-generated OpenAPI documentation for client code generation.

#### Scenario: OpenAPI schema available
- **WHEN** client requests `GET /openapi.json`
- **THEN** system returns valid OpenAPI 3.0.0 JSON schema describing the `/extract` endpoint

#### Scenario: Interactive documentation
- **WHEN** client navigates to `GET /docs`
- **THEN** system serves interactive Swagger UI showing the `/extract` endpoint and request/response examples

### Requirement: Error handling
The system SHALL return appropriate HTTP status codes and error messages for all failure cases.

#### Scenario: LLM provider error
- **WHEN** extraction fails due to LLM provider error (rate limit, service unavailable)
- **THEN** system returns HTTP 503 Service Unavailable with error message

#### Scenario: Malformed JSON
- **WHEN** client sends malformed JSON body
- **THEN** system returns HTTP 400 Bad Request with JSON parse error

#### Scenario: Server error
- **WHEN** extraction encounters unexpected error (e.g., pipeline crash)
- **THEN** system returns HTTP 500 Internal Server Error with generic error message (no sensitive details)

### Requirement: Request/Response format
The API SHALL use standardized JSON formats for all requests and responses.

#### Scenario: Request format
- **WHEN** client constructs request to `POST /extract`
- **THEN** request body SHALL be valid JSON: `{"text": "<document_text>"}`

#### Scenario: Success response format
- **WHEN** extraction succeeds
- **THEN** response body SHALL be: `{"result": {...extraction result...}, "metadata": {"tokens_used": <number>}}`

#### Scenario: Error response format
- **WHEN** extraction fails or validation fails
- **THEN** response body SHALL be: `{"error": "<error_message>", "detail": "<optional_details>"}`

### Requirement: Content type handling
The API SHALL handle request and response content types correctly.

#### Scenario: Request content type
- **WHEN** client sends `POST /extract` with `Content-Type: application/json`
- **THEN** system accepts and processes the request

#### Scenario: Response content type
- **WHEN** extraction completes
- **THEN** system responds with `Content-Type: application/json`
