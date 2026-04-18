# Directory Structure

**Analysis Date:** 2026-04-18

## Directory Layout

```
docextract/
├── src/docextract/          # Main package
│   ├── cli.py               # Command-line interface
│   ├── llm/                 # LLM provider abstraction
│   ├── pipeline/            # Orchestration logic
│   ├── tools/               # Document readers
│   ├── schemas/             # Pydantic extraction schemas
│   ├── prompts/             # LLM prompt templates
│   └── observability/       # Logging and token tracking
├── tests/                   # Test suite
│   ├── unit/                # Unit tests
│   ├── integration/         # Integration tests
│   └── fixtures/            # Test data and recorded responses
├── docs/                    # Documentation
│   ├── ARCHITECTURE.md      # System design
│   └── adrs/                # Architecture Decision Records
├── specs/                   # Evaluation specifications
└── eval/                    # Evaluation tooling
```

## Key Locations

### Source Code

**Entry Point:**
- `src/docextract/cli.py` — Command-line interface, main entry point

**Core Abstractions:**
- `src/docextract/llm/base.py` — `LLMClient` interface
- `src/docextract/tools/base.py` — `DocumentReader` interface
- `src/docextract/pipeline/orchestrator.py` — `Orchestrator` extraction loop

**Provider Implementations:**
- `src/docextract/llm/openai_provider.py` — OpenAI LLM client
- `src/docextract/tools/text_reader.py` — Plain text reader
- `src/docextract/tools/markdown_reader.py` — Markdown reader

**Observability:**
- `src/docextract/observability/logger.py` — Structured logging setup
- `src/docextract/observability/tracker.py` — Token usage tracking
- `src/docextract/llm/token_tracker.py` — Token tracking decorator

**Schemas:**
- `src/docextract/schemas/invoice.py` — Invoice extraction schema example
- `src/docextract/prompts/invoice_extraction.py` — Invoice prompt template

### Tests

**Test Organization:**
- `tests/unit/` — Fast, isolated unit tests
- `tests/integration/` — Full pipeline tests with recorded LLM responses
- `tests/fixtures/` — Test documents and recorded API responses
- `tests/conftest.py` — Pytest configuration and shared fixtures

**Test Files:**
- `tests/unit/test_*.py` — Unit tests by module
- `tests/integration/test_*.py` — Integration tests
- `tests/MANUAL_TESTING.md` — Manual testing procedures

### Documentation

**Core Docs:**
- `README.md` — Project overview and quick start
- `docs/ARCHITECTURE.md` — System design and patterns
- `docs/adrs/` — Architecture Decision Records (ADRs)

**Evaluation:**
- `specs/` — Evaluation task specifications
- `eval/` — Evaluation harness and judging criteria

## Naming Conventions

### Files

**Python Modules:**
- Snake case: `token_tracker.py`, `openai_provider.py`
- Test files: `test_<module_name>.py`
- Interface files: `base.py` for abstract base classes

**Documentation:**
- Uppercase: `README.md`, `ARCHITECTURE.md`
- ADRs: `docs/adrs/NNN-<slug>.md` (e.g., `001-async-not-needed.md`)

### Code

**Classes:**
- PascalCase: `LLMClient`, `DocumentReader`, `Orchestrator`
- Interfaces end with base class name: `LLMClient` (not `ILLMClient`)

**Functions/Methods:**
- Snake case: `extract_structured_data`, `read_document`
- Private methods: `_internal_helper`

**Variables:**
- Snake case: `token_count`, `retry_attempts`
- Constants: `MAX_RETRIES`, `DEFAULT_MODEL`

### Package Structure

**Pattern:** Flat module structure with clear separation by concern
- Each major component in its own directory: `llm/`, `pipeline/`, `tools/`
- `__init__.py` exports public API only
- Implementation details stay in module files

## Where to Add New Code

### New LLM Provider
1. Create `src/docextract/llm/<provider>_provider.py`
2. Implement `LLMClient` interface from `src/docextract/llm/base.py`
3. Add to `src/docextract/llm/__init__.py` exports
4. Add integration test in `tests/integration/test_<provider>.py`
5. Document in `docs/ARCHITECTURE.md` extension points

### New Document Reader
1. Create `src/docextract/tools/<format>_reader.py`
2. Implement `DocumentReader` interface from `src/docextract/tools/base.py`
3. Add to `src/docextract/tools/__init__.py` exports
4. Add test fixtures in `tests/fixtures/documents/<format>/`
5. Add unit tests in `tests/unit/test_<format>_reader.py`

### New Extraction Schema
1. Create `src/docextract/schemas/<domain>.py` with Pydantic model
2. Create `src/docextract/prompts/<domain>_extraction.py` with prompt template
3. Add to respective `__init__.py` exports
4. Add test fixtures and integration tests

### New ADR
1. Create `docs/adrs/NNN-<decision-slug>.md` (increment NNN)
2. Follow existing ADR template (context, decision, consequences)
3. Update `docs/adrs/README.md` if it exists

## Special Directories

**`tests/fixtures/`**
- Contains test documents and recorded LLM responses
- Recorded responses enable fast, deterministic tests without API calls
- Use `DOCEXTRACT_RECORD=1` env var to re-record fixtures

**`specs/`**
- Evaluation task specifications (read-only for development)
- Maintained separately as evaluation inputs
- Do not modify during implementation work

**`eval/`**
- Evaluation harness tooling (read-only for development)
- Contains judging prompts and scoring rubrics
- Separate from main codebase

**`.claude/`**
- GSD framework configuration and workflows
- Not part of the DocExtract package
- Development tooling only

---
*Analysis date: 2026-04-18*
