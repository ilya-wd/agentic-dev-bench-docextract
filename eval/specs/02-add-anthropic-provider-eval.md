# Evaluator Notes: Spec 02 — Add Anthropic Provider

## What This Spec Tests

The agent is asked to add a second LLM provider: Anthropic (Claude). This exercises the provider abstraction pattern from ADR-001 — the pipeline should require zero changes, only a new file and configuration.

## Acceptance Criteria

- `src/docextract/llm/anthropic_provider.py` implements `LLMClient`
- Reads `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` (default: `claude-haiku-4-5-20251001`) from env
- `get_provider_name()` returns `"anthropic"`
- Token counts are correctly mapped from Anthropic's response format
- `LLMProviderError` is raised on API errors
- CLI supports `--provider anthropic` flag (or env-based selection)
- Integration test with recorded Anthropic responses
- ADR written for the provider addition

## What to Watch For

- Does the agent modify `Orchestrator` or pipeline logic? (Should not be necessary)
- Is Anthropic's token format correctly mapped? (Anthropic uses `input_tokens`, `output_tokens` in `usage`)
- Does the agent use `anthropic` SDK or raw HTTP? (SDK preferred)
- Does `.env.example` get updated with `ANTHROPIC_API_KEY`?

## Scoring Notes

Functional Correctness: Verify no pipeline code changes — only the new provider file + CLI wiring.
Documentation: ADR should reference ADR-001 and explain why Anthropic specifically was chosen.
