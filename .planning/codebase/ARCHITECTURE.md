# Architecture

**Analysis Date:** 2026-04-18

## Pattern Overview

**Overall:** Layered Pipeline Architecture with Decorator-based Observability

**Key Characteristics:**
- Provider-agnostic abstraction over LLM clients using ABC pattern
- Decorator pattern for cross-cutting concerns (token tracking, logging)
- Synchronous pipeline with explicit retry logic
- Schema-driven validation using Pydantic models
- Pluggable document readers via strategy pattern

## Layers

**CLI Layer:**
- Purpose: Command-line interface and argument parsing
- Location: `src/docextract/cli.py`
- Contains: Click-based commands, argument parsing, output formatting
- Depends on: Pipeline, LLM providers, Tools, Observability
- Used by: End users via command line

**Pipeline Layer:**
- Purpose: Orchestrates extraction workflow with retry logic
- Location: `src/docextract/pipeline/`
- Contains: `Orchestrator` (main extraction loop), `Validator` (schema validation wrapper)
- Depends on: LLM clients, Tools, Schemas, Prompts, Observability
- Used by: CLI layer

**LLM Layer:**
- Purpose: Provider-agnostic interface to language models
- Location: `src/docextract/llm/`
- Contains: `LLMClient` ABC, `OpenAIProvider` implementation, `TokenTracker` decorator
- Depends on: Base abstractions only (no upstream dependencies)
- Used by: Pipeline orchestrator

**Tools Layer:**
- Purpose: Document reading and format handling
- Location: `src/docextract/tools/`
- Contains: `DocumentReader` ABC, `TextReader`, `MarkdownReader`
- Depends on: Base abstractions only
- Used by: Pipeline orchestrator

**Schemas Layer:**
- Purpose: Extraction target definitions and validation models
- Location: `src/docextract/schemas/`
- Contains: Pydantic models (`Invoice`, `LineItem`)
- Depends on: Pydantic library only
- Used by: Pipeline validator, prompt templates

**Prompts Layer:**
- Purpose: LLM prompt templates for extraction and retry
- Location: `src/docextract/prompts/`
- Contains: System prompts, extraction templates, retry templates
- Depends on: Schemas (for JSON schema generation)
- Used by: Pipeline orchestrator

**Observability Layer:**
- Purpose: Structured logging and token usage tracking
- Location: `src/docextract/observability/`
- Contains: `logger.py` (structlog configuration), `tracker.py` (TokenTracker re-export)
- Depends on: LLM abstractions (for token tracking)
- Used by: All layers for logging and metrics

## Data Flow

**Single Document Extraction:**

1. CLI receives file path → creates Orchestrator with TokenTracker-wrapped LLMClient
2. Orchestrator generates session UUID → selects DocumentReader by file extension
3. DocumentReader reads file → returns DocumentContent (text + metadata)
4. Orchestrator generates extraction prompt → includes schema JSON + document text
5. LLMClient.complete() sends prompt → TokenTracker records to SQLite → provider calls API
6. LLMResponse returns → Orchestrator extracts JSON from response content
7. Validator validates JSON against Pydantic schema
8. **[SUCCESS PATH]** → Returns ExtractionResult with Invoice + token metrics
9. **[FAILURE PATH]** → Formats validation errors → generates retry prompt with errors
10. Retry loop (up to max_retries) → repeats steps 5-7 with error feedback
11. **[EXHAUSTED RETRIES]** → Raises ExtractionError

**Batch Processing:**

1. CLI scans directory → filters files by supported extensions
2. Processes each file sequentially using single-document flow
3. Continues on individual failures → logs errors
4. Aggregates success/failure counts and total tokens

**State Management:**
- Stateless per request (session_id tracks individual extractions)
- SQLite database maintains token usage history across sessions
- No in-memory state persistence between CLI invocations

## Key Abstractions

**LLMClient (Abstract Base Class):**
- Purpose: Provides uniform interface to different LLM providers
- Examples: `src/docextract/llm/base.py`, `src/docextract/llm/openai_provider.py`
- Pattern: Abstract factory with decorator (TokenTracker wraps any LLMClient)

**DocumentReader (Abstract Base Class):**
- Purpose: Handles different document formats uniformly
- Examples: `src/docextract/tools/text_reader.py`, `src/docextract/tools/markdown_reader.py`
- Pattern: Strategy pattern (readers registered in dict by file extension)

**ExtractionResult (Dataclass):**
- Purpose: Encapsulates successful extraction with metadata
- Examples: `src/docextract/pipeline/orchestrator.py`
- Pattern: Value object containing Invoice + session tracking + token metrics

**Pydantic Models (BaseModel):**
- Purpose: Define extraction schemas with validation and JSON schema generation
- Examples: `src/docextract/schemas/invoice.py`
- Pattern: Schema-as-code (dual use: runtime validation + prompt documentation)

## Entry Points

**CLI Entry Point:**
- Location: `src/docextract/cli.py`
- Triggers: Command-line invocation via `docextract` command
- Responsibilities: Parse arguments, build Orchestrator, format output, handle errors

**Script Entry Point:**
- Location: `pyproject.toml` defines `docextract = "docextract.cli:cli"`
- Triggers: `uv run docextract` or installed package command
- Responsibilities: Delegates to Click CLI group

**Package Import:**
- Location: `src/docextract/__init__.py`
- Triggers: `import docextract` in Python code
- Responsibilities: Exposes version string only (library usage requires explicit imports)

## Error Handling

**Strategy:** Explicit exception hierarchy with layered propagation

**Patterns:**
- Each layer defines domain-specific exceptions
- Exceptions propagate upward with context enrichment
- CLI layer catches all and formats for user display
- Batch mode: document-level exceptions logged, batch continues

**Exception Hierarchy:**
```
Exception
├── LLMProviderError (llm/openai_provider.py)
│   └── Network failures, auth errors, rate limits
├── DocumentReadError (tools/text_reader.py, tools/markdown_reader.py)
│   └── File not found, permission denied, encoding errors
├── ValidationError (pipeline/validator.py)
│   └── Pydantic validation failures, JSON decode errors
└── ExtractionError (pipeline/orchestrator.py)
    └── All retries exhausted, unsupported extension
```

**Retry Logic:**
- ValidationError triggers retry with error feedback to LLM
- Maximum retries configurable (default: 2)
- Each retry includes validation errors in prompt
- After exhaustion: ValidationError wrapped in ExtractionError

## Cross-Cutting Concerns

**Logging:** 
- Structured JSON logging via structlog to stderr
- All operations emit log events with session_id
- Key events: extraction_start, document_read, llm_call, validation_success/failure, retry, extraction_failed
- Configuration in `src/docextract/observability/logger.py`

**Validation:** 
- Schema validation via Pydantic `model_validate_json()`
- Validation errors formatted for LLM feedback
- No automatic string normalization (intentional design decision per ADR-004)
- Wrapper in `src/docextract/pipeline/validator.py`

**Authentication:** 
- LLM provider API keys from environment variables
- OpenAI: `OPENAI_API_KEY` (required for OpenAIProvider)
- No authentication needed for document reading or validation

**Token Tracking:**
- Every LLM call recorded to SQLite database
- Schema: timestamp, provider, model, input/output/total tokens, latency, caller, session_id
- Database path: `.eval/tokens.db` (configurable via `DOCEXTRACT_TOKEN_DB`)
- Query commands: `docextract token-report --session UUID` or `--last N`
- Implementation: `src/docextract/llm/token_tracker.py`

---

*Architecture analysis: 2026-04-18*
