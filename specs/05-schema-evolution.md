# Spec 05: Schema Evolution — Purchase Order Extraction

## Background

DocExtract currently extracts one document type: invoices. The architecture was designed to support multiple schemas (see `docs/ARCHITECTURE.md`, extension points section). Adding a new schema should require only new files — no changes to the pipeline or CLI core.

## Task

Add extraction support for **Purchase Orders**.

## Purchase Order Schema

A purchase order should extract:

- `po_number: str` — purchase order identifier
- `buyer_name: str` — name of the buying organization
- `seller_name: str` — name of the selling organization
- `issue_date: date` — date the PO was issued
- `requested_delivery_date: date | None` — requested delivery date, if present
- `approved_by: str | None` — name of approving authority, if present
- `line_items: list[POLineItem]` (min 1) — each with:
  - `part_number: str | None`
  - `description: str`
  - `quantity: float` (≥ 0)
  - `unit_price: float` (≥ 0)
  - `total: float` (≥ 0)
- `subtotal: float` (≥ 0)
- `currency: str` (default: "USD")
- `notes: str | None`

## Acceptance Criteria

1. `src/docextract/schemas/purchase_order.py` defines `PurchaseOrder` and `POLineItem`.
2. `src/docextract/prompts/purchase_order_extraction.py` has extraction prompt templates.
3. The `extract` CLI command supports `--schema [invoice|purchase_order]` flag (default: `invoice`).
4. A sample purchase order document added to `tests/fixtures/documents/sample_po.txt`.
5. Recorded fixture and integration test for purchase order extraction.
6. `docs/ARCHITECTURE.md` extension points section updated.
7. All existing tests still pass.

## Technical Notes

- The `Orchestrator` and `validator.py` should require **zero changes** (they are schema-agnostic).
- Follow the same patterns as `Invoice` and `invoice_extraction.py`.

## Definition of Done

- `make gate` passes
- `uv run docextract extract tests/fixtures/documents/sample_po.txt --schema purchase_order` works
