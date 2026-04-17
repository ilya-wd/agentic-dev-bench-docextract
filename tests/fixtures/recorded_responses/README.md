# Recorded LLM Response Fixtures

These JSON files contain pre-recorded LLM interactions used by tests. Tests MUST NOT make live API calls.

## Fixture Format

Each file has:
- `metadata`: recording context (timestamp, provider, model, description)
- `interactions`: ordered list of request/response pairs

The `RecordedLLMClient` replays interactions in order, popping one per `complete()` call.

## Available Fixtures

| File | Description |
|---|---|
| `simple_invoice_extraction.json` | Clean invoice, succeeds on first attempt |
| `messy_invoice_extraction.json` | Informal invoice with missing optional fields, succeeds on first attempt |
| `multi_item_invoice_extraction.json` | 10-item EUR invoice, succeeds on first attempt |
| `validation_failure_then_success.json` | First response invalid, second response valid (retry scenario) |
| `all_retries_exhausted.json` | All three attempts invalid, triggers ExtractionError |

## Recording New Fixtures

Set `DOCEXTRACT_RECORD=1` and run the target test with a real API key:

```bash
DOCEXTRACT_RECORD=1 OPENAI_API_KEY=sk-... pytest tests/integration/test_pipeline_end_to_end.py::test_extract_simple_invoice -v
```

The `RecordedLLMClient` will proxy to the real provider and save the responses to a new fixture file named after the test.

**Important:** After recording, verify the fixture produces valid `Invoice` objects before committing.
