# DocExtract

Document-to-structured-data extraction pipeline using LLMs.

## Installation

```bash
uv sync
```

## Usage

### CLI Commands

#### Extract from a single document

```bash
docextract extract path/to/document.txt

# Save output to file
docextract extract path/to/document.txt --output result.json

# Enable verbose logging
docextract extract path/to/document.txt --verbose
```

#### Batch processing

```bash
docextract batch path/to/documents/

# Save all results to a directory
docextract batch path/to/documents/ --output-dir results/
```

#### Token usage report

```bash
# Show last 10 sessions
docextract token-report

# Show specific session
docextract token-report --session <session-id>

# Show last N sessions
docextract token-report --last 20
```

### Web Server

Start the web server to access DocExtract via HTTP API or web UI:

```bash
docextract serve

# Custom host and port
docextract serve --host 0.0.0.0 --port 3000
```

Once running, the server provides:

- **REST API** at `POST /extract` - programmatic document extraction
- **Interactive API docs** at `/docs` - Swagger UI for testing the API
- **Web UI** at `/` - simple interface for manual document extraction

#### API Usage

Extract data from a document using the REST API:

```bash
curl -X POST http://localhost:8000/extract \
  -H "Content-Type: application/json" \
  -d '{"text": "Invoice #12345\nDate: 2024-01-15\nTotal: $250.00"}'
```

Response:

```json
{
  "result": {
    "invoice_number": "12345",
    "date": "2024-01-15",
    "total": 250.0,
    "line_items": []
  },
  "metadata": {
    "session_id": "abc-123",
    "tokens_used": 450,
    "attempts": 1,
    "latency_ms": 1234.5
  }
}
```

**API Endpoints:**

- `POST /extract` - Extract structured data from document text
  - Request: `{"text": "<document_text>"}`
  - Response: `{"result": {...}, "metadata": {...}}`
  - Status codes: 200 (success), 400 (validation error), 500 (extraction error)

- `GET /docs` - Interactive API documentation (Swagger UI)
- `GET /openapi.json` - OpenAPI schema for client code generation
- `GET /` - Web UI for manual extraction

#### Web UI

Open `http://localhost:8000` in your browser to access the web interface:

1. Paste document text into the text area
2. Click "Extract Data"
3. View the extracted structured data and metadata

The web UI is designed for non-technical users and requires no setup or configuration.

## Development

### Run tests

```bash
make test                 # All tests
make test-unit            # Unit tests only
make test-integration     # Integration tests only
```

### Code quality

```bash
make lint                 # Check code style
make typecheck            # Run type checking
make format               # Auto-format code
make gate                 # Run all quality checks
```

### Configuration

DocExtract uses environment variables for configuration:

- `OPENAI_API_KEY` - OpenAI API key (required)
- `DOCEXTRACT_TOKEN_DB` - Path to token tracking database (default: `.eval/tokens.db`)

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for system architecture details.

## License

This project is part of an evaluation framework for agentic development tools.
