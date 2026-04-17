# Manual CLI Testing Scenarios

Requires a real `OPENAI_API_KEY` in `.env`. Run `cp .env.example .env` and fill it in first.

## 1. Single extraction (stdout)

```bash
uv run docextract extract tests/fixtures/documents/simple_invoice.txt
```
Expected: JSON with `vendor_name: "Acme Corporation"`, 3 line items, `total_amount: 1971.0`.

## 2. Single extraction (file output)

```bash
uv run docextract extract tests/fixtures/documents/messy_invoice.txt --output /tmp/messy_result.json
cat /tmp/messy_result.json
```
Expected: JSON written to file, `due_date: null`, `tax_amount: null`.

## 3. Batch extraction

```bash
uv run docextract batch tests/fixtures/documents/
```
Expected: 3 JSON blobs on stdout, summary line with `3 documents | 3 succeeded | 0 failed`.

## 4. Batch with output directory

```bash
uv run docextract batch tests/fixtures/documents/ --output-dir /tmp/batch_out/
ls /tmp/batch_out/
```
Expected: `simple_invoice.json`, `messy_invoice.json`, `multi_item_invoice.json`.

## 5. Token report after extractions

```bash
uv run docextract token-report
```
Expected: list of recent session UUIDs with call counts and token totals.

## 6. Token report for a specific session

```bash
# Copy a session ID from the output above
uv run docextract token-report --session <uuid>
```
Expected: JSON with `call_count`, `total_tokens`, `estimated_cost_usd`.

## 7. Retry behavior (simulate validation failure)

Set `max_retries` and use a document that triggers retries:
```bash
uv run docextract extract tests/fixtures/documents/messy_invoice.txt --max-retries 1 --verbose
```
Expected: verbose logs showing `llm_call`, `validation_success` (or `retry` if first attempt fails).

## 8. Unsupported file extension

```bash
uv run docextract extract tests/fixtures/documents/simple_invoice.txt --output /dev/null
echo "exit: $?"
```
Rename a file to `.csv` and try:
```bash
cp tests/fixtures/documents/simple_invoice.txt /tmp/invoice.csv
uv run docextract extract /tmp/invoice.csv
```
Expected: error message about unsupported extension, exit code 1.
