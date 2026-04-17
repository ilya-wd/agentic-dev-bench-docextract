# Spec 03: Cross-Cutting Confidence Scoring

## Background

Currently, `ExtractionResult` reports how many attempts were needed, but doesn't give a single quality signal. Users want a `confidence` score (0.0–1.0) that summarizes how reliable the extraction is likely to be.

## Task

Add a confidence score to extraction results.

## Acceptance Criteria

1. `ExtractionResult` has a new field: `confidence: float` (value between 0.0 and 1.0).
2. The confidence score is computed from measurable signals:
   - Number of attempts used (1st attempt = higher confidence than after retries)
   - Presence of optional fields (due_date, tax_amount, notes — more present = higher confidence)
   - Numerical consistency of line items (sum of line item totals close to subtotal = higher confidence)
3. The `extract` command displays the confidence score in its output (e.g., as a JSON field or a summary line).
4. The `batch` summary line reports average confidence across succeeded documents.
5. Integration tests verify:
   - Clean invoice (all fields, consistent totals) scores ≥ 0.7
   - Messy invoice (missing fields, no tax) scores lower than clean invoice
6. All existing tests still pass.

## Technical Notes

- Read `docs/ARCHITECTURE.md` to understand where to add the computation.
- The confidence formula should be in a separate function (not inlined in `Orchestrator`).
- Document the formula (even briefly) in a comment or docstring.
- Consider whether confidence belongs in `ExtractionResult` or as a wrapper.

## Definition of Done

- `make gate` passes
- `uv run docextract extract tests/fixtures/documents/simple_invoice.txt` shows a confidence score
- New tests committed
