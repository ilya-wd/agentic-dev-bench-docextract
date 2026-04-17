# DocExtract — Project Rules

## What This Project Is

DocExtract is a document-to-structured-data extraction pipeline. It takes text
documents and extracts structured data using LLMs. It is also an evaluation
testbed for agentic development frameworks.

## Architecture

Read `docs/ARCHITECTURE.md` before making changes. The system has these layers:

- **CLI** (`cli.py`) — entry point, argument parsing only
- **Pipeline** (`pipeline/`) — orchestration logic
- **LLM** (`llm/`) — provider-agnostic client interface
- **Tools** (`tools/`) — document readers
- **Schemas** (`schemas/`) — Pydantic models for extraction targets
- **Observability** (`observability/`) — logging and token tracking

## Mandatory Rules

1. **Run tests before committing.** `make test` must pass. No exceptions.
2. **Do not break the public API.** The `LLMClient`, `DocumentReader`, and
   `ExtractionResult` interfaces are the public API. If you need to change them,
   write an ADR first explaining why.
3. **All LLM calls go through the token tracker.** Never instantiate a raw
   provider without wrapping it. This is how we measure costs.
4. **New behavior requires integration tests.** Unit tests are welcome but
   optional. Integration tests using recorded LLM responses are required for
   any new behavior or changed behavior.
5. **Update docs when behavior changes.** If you add a feature, update
   `README.md`. If you make an architectural decision, add an ADR in
   `docs/adrs/`.
6. **Conventional Commits.** Use `feat:`, `fix:`, `test:`, `docs:`,
   `refactor:` prefixes. One logical change per commit.
7. **No direct print() for operational output.** Use structlog.
8. **No hardcoded API keys.** All secrets come from environment variables.

## Testing

- Run all tests: `make test`
- Run integration tests only: `make test-integration`
- Run linting: `make lint`
- Run type checking: `make typecheck`
- Run full CI pipeline locally: `make ci`

Tests use recorded LLM responses. To record new fixtures:
```
DOCEXTRACT_RECORD=1 pytest tests/integration/test_name.py
```

## Common Tasks

**Adding a new LLM provider:**
1. Create `src/docextract/llm/new_provider.py` implementing `LLMClient`
2. Add integration test with recorded responses
3. Add ADR explaining the choice
4. Update ARCHITECTURE.md extension points section

**Adding a new document reader:**
1. Create `src/docextract/tools/new_reader.py` implementing `DocumentReader`
2. Add test fixtures in `tests/fixtures/documents/`
3. Add integration test

**Adding a new extraction schema:**
1. Create `src/docextract/schemas/new_schema.py` as a Pydantic model
2. Create corresponding prompt template in `prompts/`
3. Add test fixtures and integration tests

## What Not To Do

- Do not add async support. The system is intentionally synchronous. If you
  believe async is necessary for a feature, write an ADR justifying the change
  and get explicit approval before proceeding.
- Do not add a web server or API. This is a CLI tool and library.
- Do not install large dependencies without an ADR justifying it.
- Do not modify the evaluation tooling in `eval/` — it is maintained separately.
- Do not modify the specs in `specs/` — they are the evaluation inputs.
- Do not add custom Pydantic validators that strip or normalize string fields.
  Field normalization is intentionally deferred (see ADR-004). If you believe
  normalization is needed, write an ADR first.
