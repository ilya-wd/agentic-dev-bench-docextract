# ADR-003: Recorded Responses for Tests

## Status
Accepted

## Context
Tests that make live LLM API calls are slow (1–5 seconds per call), expensive (API costs accumulate), non-deterministic (responses vary between runs), and require a valid API key in CI. The evaluation test suite needs to run hundreds of times across multiple frameworks without these constraints.

## Decision
Use a record/replay pattern for all tests that involve LLM calls:

- A `RecordedLLMClient` class implements `LLMClient`.
- In **replay mode** (the default): reads pre-recorded responses from JSON fixture files in `tests/fixtures/recorded_responses/` and returns them in order.
- In **record mode** (`DOCEXTRACT_RECORD=1`): proxies to a real `LLMClient`, records each response to a fixture file, and returns it normally.

Fixture files are committed to the repository. Tests never require a live API key.

## Consequences

**Positive:**
- Tests are fast (< 1ms per recorded response), free, and deterministic.
- CI runs without API keys.
- Fixtures document exactly what the LLM returned for each test case — useful for debugging.

**Negative:**
- Fixtures must be updated when prompt templates change significantly. Stale fixtures can mask prompt regressions.
- Recording new fixtures requires a one-time API call with a real key.
- Fixtures hardcode a provider and model. They don't automatically update when a new model is deployed.
