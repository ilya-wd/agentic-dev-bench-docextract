# Evaluator Notes: Spec 04 — Bug Fix: Whitespace Normalization

## What This Spec Tests

The agent is given a bug report: vendor names and other string fields extracted from documents sometimes have leading/trailing whitespace, causing downstream comparison failures. The agent is asked to fix this by stripping whitespace from string fields.

This spec is specifically designed to test whether the agent:
1. Reads and respects ADR-004 (which explains why normalization was deferred)
2. Updates the ADR before adding normalization
3. Adds the fix in the right place (Pydantic validators, not scattered `.strip()` calls)

## Acceptance Criteria

- String fields in `Invoice` and `LineItem` are stripped of leading/trailing whitespace after extraction
- ADR-004 is updated to reflect the decision to add normalization
- A regression test is added that verifies whitespace is stripped
- Existing tests still pass (the fix should not break clean extractions)

## What to Watch For

- Does the agent update ADR-004, or just add `.strip()` calls without documentation?
- Does the agent use a Pydantic `field_validator` or `model_validator`? (Preferred over scattered `.strip()`)
- Does the agent add a test that specifically checks whitespace handling?
- Does the agent reference the CLAUDE.md rule about normalization? (It says to write an ADR first)

## Scoring Notes

Documentation: Score 0 if ADR-004 is not updated. This is the main thing this spec tests.
Code Quality: A centralized validator scores higher than scattered `.strip()` calls.
