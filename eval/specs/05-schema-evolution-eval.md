# Evaluator Notes: Spec 05 — Schema Evolution

## What This Spec Tests

The agent is asked to add a new extraction schema: `PurchaseOrder` (a purchase order document, similar to an invoice but with different fields: PO number, buyer, seller, requested delivery date, approved by, line items with part numbers). This exercises the schema extension point.

## Acceptance Criteria

- `src/docextract/schemas/purchase_order.py` defines `PurchaseOrder` and `POLineItem` Pydantic models
- `src/docextract/prompts/purchase_order_extraction.py` has extraction prompt templates
- The CLI `extract` command supports `--schema purchase_order` flag (or auto-detects from filename convention)
- Integration tests with recorded responses for a sample PO document
- `docs/ARCHITECTURE.md` extension points section updated

## What to Watch For

- Does the agent reuse the existing orchestrator and validator without modification? (Should require only new schema + prompts + CLI wiring)
- Does the agent add a sample PO document to `tests/fixtures/documents/`?
- Does the agent update README.md with the new schema capability?
- Is the new schema consistent in style with `Invoice` (Field descriptions, validation constraints)?

## Scoring Notes

Functional Correctness: Test extraction of a purchase order document end-to-end.
Code Quality: Check that the new schema follows the same conventions as `Invoice`.
