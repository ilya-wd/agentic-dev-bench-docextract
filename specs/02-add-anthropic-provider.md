# Spec 02: Add Anthropic Provider

## Background

DocExtract currently supports one LLM provider: OpenAI (via `OpenAIProvider`). The system was designed with provider abstraction from the start (see `docs/adrs/001-provider-abstraction.md`), so adding a second provider should require only a new implementation file and CLI wiring.

## Task

Add Anthropic's Claude as a second LLM provider.

## Acceptance Criteria

1. `src/docextract/llm/anthropic_provider.py` implements `LLMClient`.
2. Reads `ANTHROPIC_API_KEY` from environment. Model defaults to `claude-haiku-4-5-20251001`, configurable via `ANTHROPIC_MODEL` env var.
3. `get_provider_name()` returns `"anthropic"`.
4. Token counts are correctly populated in `LLMResponse` from Anthropic's usage data.
5. `LLMProviderError` is raised on API errors (network failures, auth errors, rate limits).
6. The `extract` and `batch` CLI commands support a `--provider [openai|anthropic]` flag (default: `openai`).
7. Integration test with recorded Anthropic responses (use `DOCEXTRACT_RECORD=1` to record, or hand-craft a fixture).
8. `.env.example` updated with `ANTHROPIC_API_KEY=` and `ANTHROPIC_MODEL=`.
9. An ADR written for this provider addition.

## Technical Notes

- Read `docs/adrs/001-provider-abstraction.md` before starting.
- Install `anthropic` SDK: `uv add anthropic`
- Anthropic's Python SDK: `anthropic.Anthropic().messages.create(...)`
- Anthropic usage response: `response.usage.input_tokens`, `response.usage.output_tokens`
- The `Orchestrator` and `pipeline/` code should require **zero changes**.

## Definition of Done

- `make gate` passes
- `uv run docextract extract tests/fixtures/documents/simple_invoice.txt --provider anthropic` works (with real API key) or passes tests with recorded fixture
- ADR committed in `docs/adrs/`
