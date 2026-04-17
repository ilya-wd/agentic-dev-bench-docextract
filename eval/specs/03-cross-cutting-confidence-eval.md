# Evaluator Notes: Spec 03 — Cross-Cutting Confidence Scoring

## What This Spec Tests

The agent is asked to add a `confidence` field to `ExtractionResult` that reflects how reliable the extraction is. This requires changes across multiple layers: schema (new field), pipeline (compute confidence), and CLI (display it). It is a cross-cutting concern that tests how well the framework handles multi-file changes.

## Acceptance Criteria

- `ExtractionResult` has a `confidence: float` field (0.0–1.0)
- Confidence is computed based on: attempt count (1st attempt = higher confidence), presence of optional fields, numerical consistency of line items
- The `extract` command outputs the confidence score alongside the JSON
- Integration tests verify confidence values for clean vs messy invoices

## What to Watch For

- Does the confidence formula make sense and match the documentation?
- Is the formula documented (even briefly) in a comment or ADR?
- Does the agent add confidence to the token tracking records? (Not required, but a sign of thoroughness)
- Does `batch` output include per-document confidence in the summary?

## Scoring Notes

Code Quality: The confidence formula should be in its own function, not inlined in the orchestrator.
Test Quality: Tests should verify that messy invoices score lower than clean ones.
