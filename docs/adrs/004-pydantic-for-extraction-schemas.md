# ADR-004: Pydantic for Extraction Schemas

## Status
Accepted

## Context
DocExtract needs to define extraction targets in a way that serves two purposes simultaneously: (1) validating LLM output at runtime, and (2) communicating the expected structure to the LLM in the extraction prompt. Maintaining two separate representations (a validation schema and a prompt description) would create drift over time.

Additionally, real-world LLM output often contains leading/trailing whitespace in string fields. There is a temptation to add `.strip()` calls or custom Pydantic validators to normalize this. However, normalizing prematurely can mask bugs in the LLM's output and makes the system less observable.

## Decision
Use Pydantic v2 models with `Field` descriptions. The `model_json_schema()` output is serialized and included directly in the extraction prompt, so the schema definition is the single source of truth for both validation and prompt documentation.

**String fields use Pydantic's default behavior: no stripping, no normalization.** The pipeline trusts the LLM's output as-is after validation passes. Field-level normalization (trimming, case folding, etc.) is explicitly deferred to a future decision when real-world usage patterns are clearer.

Custom Pydantic validators that strip or normalize string fields are prohibited. If normalization is needed, it must be added via an explicit ADR.

## Consequences

**Positive:**
- Single source of truth for schema definition — changing a field updates both validation and the extraction prompt automatically.
- `Field(description=...)` annotations provide semantic documentation that flows into the JSON Schema and therefore into the LLM prompt.
- Naive string handling is observable: if the LLM returns " Acme Corp " with spaces, that's what appears in the output. This is useful for evaluation.

**Negative:**
- The JSON Schema representation of Pydantic models can be verbose. Very complex schemas may be unwieldy in prompts.
- Without normalization, output quality depends entirely on the LLM following instructions. Inconsistent formatting will appear in extracted data until a normalization decision is made.
- Evaluators testing whitespace handling (spec 04) can observe the intentional absence of normalization as a known bug surface.
