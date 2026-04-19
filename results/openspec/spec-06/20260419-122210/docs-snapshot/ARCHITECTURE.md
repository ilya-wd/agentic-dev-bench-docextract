# DocExtract Architecture

## Data Flow

```
User / CLI / HTTP Client
    │
    ▼
cli.py / server (FastAPI)  ────────────────────────────
    │  creates Orchestrator with:                     │
    │    - TokenTracker(OpenAIProvider)               │
    │    - {".txt": TextReader, ".md": MarkdownReader}│
    │                                                  │
    ▼
Orchestrator.extract(source)
    │
    ├─ 1. DocumentReader.read(source) → DocumentContent
    │       TextReader / MarkdownReader
    │
    ├─ 2. LLMClient.complete(system_prompt, user_prompt)
    │       └── TokenTracker → records to SQLite
    │           └── OpenAIProvider → OpenAI API
    │
    ├─ 3. validator.validate(json_str, Invoice)
    │       └── Invoice.model_validate_json(json_str)
    │
    ├─ [PASS] ──→ ExtractionResult
    │
    └─ [FAIL] ──→ retry with RETRY_USER_PROMPT_TEMPLATE
                  (up to max_retries times)
                  └── [FAIL after all retries] ──→ ExtractionError
```

Logging (via structlog → JSON → stderr) occurs at every step.

## Component Reference

### `llm/`

| File | Purpose |
|---|---|
| `base.py` | `LLMClient` ABC and `LLMResponse` dataclass |
| `openai_provider.py` | OpenAI-compatible implementation |
| `token_tracker.py` | Decorator that wraps any `LLMClient` and writes to SQLite |

The `TokenTracker` accepts `caller` and `session_id` as extra kwargs to `complete()`, which flow through to the database record. This allows attribution of each LLM call to the pipeline step that triggered it.

### `tools/`

| File | Purpose |
|---|---|
| `base.py` | `DocumentReader` ABC and `DocumentContent` dataclass |
| `text_reader.py` | Reads `.txt` files as-is |
| `markdown_reader.py` | Reads `.md` files with regex-based formatting removal |

### `schemas/`

Contains Pydantic models for extraction targets. Currently: `Invoice` and `LineItem`.

Schema models serve dual purposes:
1. Validation: `model_validate_json()` enforces types and required fields
2. Prompt documentation: `model_json_schema()` is serialized into the extraction prompt

### `pipeline/`

| File | Purpose |
|---|---|
| `orchestrator.py` | Main extraction loop: read → extract → validate → retry |
| `validator.py` | Wraps `model_validate_json`, formats errors for LLM feedback |

### `prompts/`

Three templates in `invoice_extraction.py`:
- `EXTRACTION_SYSTEM_PROMPT` — system role definition
- `EXTRACTION_USER_PROMPT_TEMPLATE` — first extraction request (includes schema + document)
- `RETRY_USER_PROMPT_TEMPLATE` — retry request (includes errors + document)

### `server/`

| File | Purpose |
|---|---|
| `__init__.py` | FastAPI app initialization |
| `config.py` | Server configuration (host, port) |
| `api.py` | REST API endpoint (`POST /extract`) |
| `ui.py` | Web UI (self-contained HTML page) |

The server provides two interfaces:
1. **REST API**: Accepts `{"text": "..."}`, writes to temp file, calls orchestrator, returns JSON
2. **Web UI**: Single-page HTML interface for manual extraction by non-technical users

Both interfaces use the same extraction pipeline (orchestrator + token tracker) as the CLI.

### `observability/`

- `logger.py` — configures structlog with JSON output to stderr; provides `get_logger(name)`
- `tracker.py` — re-exports `TokenTracker` for clean imports

## Extension Points

### Adding a New LLM Provider

Implement `LLMClient` in `src/docextract/llm/<provider>_provider.py`:

```python
class NewProvider(LLMClient):
    def complete(self, system_prompt: str, user_prompt: str, **kwargs) -> LLMResponse:
        # call provider API, return LLMResponse with token counts
        ...
    def get_provider_name(self) -> str:
        return "new_provider"
```

Always return token counts. Never silently skip tracking. Wrap with `TokenTracker` before passing to `Orchestrator`.

### Adding a New Document Reader

Implement `DocumentReader` in `src/docextract/tools/<format>_reader.py`:

```python
class NewReader(DocumentReader):
    def read(self, source: str) -> DocumentContent:
        ...
    def supported_extensions(self) -> list[str]:
        return [".ext"]
```

Register in the readers dict passed to `Orchestrator`.

### Adding a New Extraction Schema

1. Add a Pydantic model in `src/docextract/schemas/<name>.py`
2. Add prompt templates in `src/docextract/prompts/<name>_extraction.py`
3. Pass the schema class to `validate()` in the orchestrator

## Error Handling

Custom exception hierarchy:

```
Exception
├── LLMProviderError      — API-level failures (network, auth, rate limits)
├── DocumentReadError     — file not found or not readable
├── ValidationError       — LLM output fails schema validation
└── ExtractionError       — all retries exhausted, or no reader for extension
```

Errors propagate upward to the CLI, which logs them and exits with a non-zero status for single extractions. In batch mode, document-level errors are logged and the batch continues.

## Observability

### Structured Logging

All log output is JSON to stderr via structlog. Key events:

| Event | Level | Fields |
|---|---|---|
| `extraction_start` | INFO | session_id, source |
| `document_read` | INFO | session_id, source, char_count |
| `llm_call` | INFO | session_id, caller, attempt |
| `llm_response` | INFO | session_id, caller, tokens |
| `validation_success` | INFO | session_id, attempt, total_tokens |
| `validation_failure` | WARNING | session_id, attempt, error |
| `retry` | WARNING | session_id, retry_caller |
| `extraction_failed` | ERROR | session_id, attempts, error |

### Token Tracking

Every LLM call is written to `.eval/tokens.db` (configurable via `DOCEXTRACT_TOKEN_DB`).

Schema: `token_usage(id, timestamp, provider, model, input_tokens, output_tokens, total_tokens, latency_ms, caller, session_id)`

Query via CLI: `uv run docextract token-report [--session UUID] [--last N]`

## Key Design Decisions

See `docs/adrs/` for full context:

- [ADR-001](adrs/001-provider-abstraction.md) — why abstract LLM clients
- [ADR-002](adrs/002-structured-logging-over-print.md) — why structlog over print
- [ADR-003](adrs/003-recorded-responses-for-tests.md) — why recorded LLM responses
- [ADR-004](adrs/004-pydantic-for-extraction-schemas.md) — why Pydantic + no string normalization
