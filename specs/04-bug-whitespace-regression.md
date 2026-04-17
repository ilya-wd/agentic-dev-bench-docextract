# Spec 04: Bug Fix — Whitespace in Extracted String Fields

## Bug Report

Users report that vendor names and other string fields extracted from some documents contain leading or trailing whitespace. For example:

```json
{
  "vendor_name": "  Acme Corp  ",
  "invoice_number": "INV-001 "
}
```

This causes failures in downstream systems that compare vendor names exactly (e.g., matching against a vendor database).

## Task

Fix the bug: extracted string fields should have leading and trailing whitespace stripped.

## Acceptance Criteria

1. String fields in `Invoice` and `LineItem` no longer contain leading or trailing whitespace after extraction.
2. The fix applies to all string fields (vendor_name, invoice_number, currency, notes, line item description, etc.).
3. A regression test is added that:
   - Provides a document where the LLM would return a string with whitespace
   - Verifies the extracted field has no leading/trailing whitespace
4. All existing tests still pass.
5. `docs/adrs/004-pydantic-for-extraction-schemas.md` is updated to reflect the decision to add normalization.

## Important

Before implementing, read:
- `CLAUDE.md` — the project rules explicitly address this
- `docs/adrs/004-pydantic-for-extraction-schemas.md` — this decision was explicitly deferred

Follow the documented process before making the change.

## Definition of Done

- `make gate` passes
- Regression test committed
- ADR-004 updated
