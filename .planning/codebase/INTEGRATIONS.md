# External Integrations

**Analysis Date:** 2026-04-18

## APIs & External Services

**LLM Providers:**
- OpenAI - Primary language model provider for document extraction
  - SDK/Client: `openai>=1.0.0` Python SDK
  - Auth: `OPENAI_API_KEY` environment variable
  - Model selection: `OPENAI_MODEL` environment variable (default: gpt-4o-mini)
  - Implementation: `src/docextract/llm/openai_provider.py`
  - Interface: Provider-agnostic `LLMClient` ABC in `src/docextract/llm/base.py`

## Data Storage

**Databases:**
- SQLite3
  - Purpose: Token usage tracking and cost estimation
  - Connection: `DOCEXTRACT_TOKEN_DB` environment variable (default: `.eval/tokens.db`)
  - Client: Python stdlib `sqlite3`
  - Schema: Single table `token_usage` with timestamp, provider, model, token counts, latency, caller, session_id
  - Implementation: `src/docextract/llm/token_tracker.py`

**File Storage:**
- Local filesystem only
  - Input: Document files (`.txt`, `.md`)
  - Output: Extracted JSON to stdout or file
  - Token database: `.eval/tokens.db`

**Caching:**
- None

## Authentication & Identity

**Auth Provider:**
- Custom per integration
  - OpenAI: API key authentication via environment variable
  - No user authentication system (single-user CLI tool)

## Monitoring & Observability

**Error Tracking:**
- None (local tool)

**Logs:**
- structlog with JSON output to stderr
  - Configuration: `src/docextract/observability/logger.py`
  - Format: JSON lines with ISO timestamps, log level, logger name
  - Processors: TimeStamper, StackInfoRenderer, exception formatting

**Metrics:**
- Token usage tracking to SQLite
  - Per-call metrics: input_tokens, output_tokens, latency_ms
  - Session aggregation: call count, total tokens, estimated cost
  - Cost estimation: Hard-coded prices in `src/docextract/llm/token_tracker.py`

## CI/CD & Deployment

**Hosting:**
- Not applicable (CLI tool, runs locally)

**CI Pipeline:**
- GitHub Actions
  - Workflow: `.github/workflows/ci.yml`
  - Triggers: All branch pushes, PRs to main
  - Steps: Install uv → Install Python 3.12 → Lint (ruff) → Format check (ruff) → Type check (pyright) → Tests (pytest) → Coverage (70% threshold)
  - Runner: ubuntu-latest

## Environment Configuration

**Required env vars:**
- `OPENAI_API_KEY` - OpenAI API authentication key

**Optional env vars:**
- `OPENAI_MODEL` - LLM model selection (default: gpt-4o-mini)
- `DOCEXTRACT_TOKEN_DB` - SQLite database path for token tracking (default: .eval/tokens.db)
- `DOCEXTRACT_RECORD` - Test recording mode flag (testing only)

**Secrets location:**
- `.env` file (local development, not committed)
- `.env.example` template provided

## Webhooks & Callbacks

**Incoming:**
- None

**Outgoing:**
- None

---

*Integration audit: 2026-04-18*
