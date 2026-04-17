# ADR-001: Provider Abstraction Pattern

## Status
Accepted

## Context
DocExtract needs to call LLMs for extraction. Different evaluation runs may use different providers (OpenAI, Anthropic, etc.). Without abstraction, every provider change would require modifying pipeline logic, which is unrelated to provider-specific concerns.

## Decision
Define an abstract `LLMClient` base class with a single `complete(system_prompt, user_prompt, **kwargs) -> LLMResponse` method. Providers implement this interface. The pipeline (`Orchestrator`) depends only on `LLMClient`, never on a concrete provider class. The `TokenTracker` is also a `LLMClient` implementation (decorator pattern) so it can be composed transparently.

Every `LLMResponse` must include token counts (`input_tokens`, `output_tokens`, `total_tokens`). If a provider's API does not return usage data, the implementation must raise `LLMProviderError` — silently skipping token tracking is not allowed.

## Consequences

**Positive:**
- Adding a new provider means one new file (`src/docextract/llm/<name>_provider.py`) with no pipeline changes.
- The `TokenTracker` decorator can wrap any provider transparently.
- Tests can inject a `RecordedLLMClient` without touching pipeline code.

**Negative:**
- Every provider must surface token counts. Providers that don't return usage data (or return partial data) require special handling.
- The synchronous interface rules out streaming responses, which some providers support natively. Async support would require an ADR.
