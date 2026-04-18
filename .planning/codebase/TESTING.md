# Testing

**Analysis Date:** 2026-04-18

## Framework

**Primary:** pytest

**Configuration:**
- `pytest.ini` or `pyproject.toml` for pytest settings
- Minimum coverage requirement: 70%
- Test discovery: `tests/` directory

**Key Dependencies:**
- pytest — test framework
- pytest-cov — coverage reporting
- pytest-mock — mocking utilities

## Test Structure

### Directory Organization

```
tests/
├── conftest.py              # Shared fixtures and configuration
├── unit/                    # Fast, isolated unit tests
│   ├── test_orchestrator.py
│   ├── test_validator.py
│   ├── test_token_tracker.py
│   └── test_readers.py
├── integration/             # Full pipeline tests
│   ├── test_extraction_pipeline.py
│   └── test_providers.py
└── fixtures/                # Test data
    ├── documents/           # Sample documents for testing
    └── recorded_responses/  # Recorded LLM API responses
```

### Test File Naming

**Pattern:** `test_<module_or_feature>.py`
- Unit tests mirror source structure: `src/docextract/llm/base.py` → `tests/unit/test_llm_base.py`
- Integration tests focus on workflows: `test_extraction_pipeline.py`

### Test Function Naming

**Pattern:** `test_<scenario>_<expected_outcome>`
- `test_extract_invoice_returns_structured_data`
- `test_missing_api_key_raises_error`
- `test_retry_exhausted_propagates_exception`

## Mocking Strategy

### Recorded LLM Responses

**Pattern:** Integration tests use pre-recorded LLM responses
- Record mode: `DOCEXTRACT_RECORD=1 pytest tests/integration/`
- Playback mode: default (no env var needed)
- Fixture location: `tests/fixtures/recorded_responses/`

**Benefits:**
- Fast test execution (no API calls)
- Deterministic results
- No API key needed for CI
- Cost-free test runs

### Mock Objects

**Where Used:**
- Unit tests mock external dependencies (LLM clients, file I/O)
- Use `pytest-mock` for temporary mocks
- Use `RecordedLLMClient` fixture for integration tests

**Example Pattern:**
```python
def test_orchestrator_retries_on_failure(mocker):
    mock_client = mocker.Mock(spec=LLMClient)
    mock_client.generate.side_effect = [APIError(), valid_response]
    orchestrator = Orchestrator(mock_client)
    result = orchestrator.extract(document)
    assert mock_client.generate.call_count == 2
```

## Fixtures

### Shared Fixtures (conftest.py)

**Common Patterns:**
- `sample_document` — test document fixture
- `mock_llm_client` — mocked LLM client
- `recorded_llm_client` — playback-mode LLM client
- `temp_output_dir` — temporary directory for output files

**Fixture Scope:**
- Function scope (default) — most fixtures
- Session scope — expensive setup (rare)

### Test Data

**Location:** `tests/fixtures/documents/`
- Invoice PDFs: `invoice_001.pdf`
- Markdown files: `sample.md`
- Plain text: `document.txt`

**Organization:** By document type and test scenario

## Coverage Requirements

**Minimum:** 70% overall coverage

**How to Check:**
```bash
make test  # runs tests with coverage report
```

**Exclusions:**
- CLI entry points (covered by integration tests)
- Debug/development utilities
- Explicit `# pragma: no cover` markers

**Coverage Reports:**
- Terminal summary after test run
- HTML report: `htmlcov/index.html`

## Common Testing Patterns

### Error Testing

**Pattern:** Test error cases explicitly
```python
def test_invalid_api_key_raises_authentication_error():
    with pytest.raises(AuthenticationError, match="Invalid API key"):
        client = OpenAIProvider(api_key="invalid")
        client.generate("test prompt")
```

### CLI Testing

**Pattern:** Use Click's testing utilities
```python
from click.testing import CliRunner

def test_cli_extract_command():
    runner = CliRunner()
    result = runner.invoke(cli, ['extract', 'document.txt'])
    assert result.exit_code == 0
```

### Parametrized Tests

**Pattern:** Test multiple scenarios with same logic
```python
@pytest.mark.parametrize("provider,expected_tokens", [
    ("openai", 150),
    ("anthropic", 145),
])
def test_token_counting(provider, expected_tokens):
    client = get_provider(provider)
    tokens = client.count_tokens("test input")
    assert tokens == expected_tokens
```

### Log Capture

**Pattern:** Verify logging behavior
```python
def test_extraction_logs_token_usage(caplog):
    orchestrator.extract(document)
    assert "Token usage:" in caplog.text
    assert "input_tokens" in caplog.text
```

## Test Execution

### Run All Tests
```bash
make test
# or
pytest
```

### Run Specific Tests
```bash
pytest tests/unit/test_orchestrator.py
pytest tests/integration/ -k "invoice"
```

### Run with Coverage
```bash
pytest --cov=src/docextract --cov-report=html
```

### Record New Fixtures
```bash
DOCEXTRACT_RECORD=1 pytest tests/integration/test_extraction.py
```

## Test Data Management

### Recorded Responses

**Format:** JSON files with request/response pairs
**Location:** `tests/fixtures/recorded_responses/<provider>_<scenario>.json`

**Structure:**
```json
{
  "prompt": "Extract invoice data...",
  "response": {...},
  "metadata": {
    "model": "gpt-4",
    "tokens": 150
  }
}
```

### Document Fixtures

**Guidelines:**
- Use realistic but simplified test documents
- Include edge cases (empty, malformed, large)
- Keep file sizes small (<10KB when possible)
- Include both valid and invalid samples

## Integration Test Strategy

**Focus:** End-to-end workflows, not unit coverage
- Test full extraction pipeline with recorded responses
- Verify CLI commands produce correct output
- Test error recovery and retry logic
- Validate observability (logging, token tracking)

**Not Mocked:**
- Pipeline orchestration logic
- Schema validation
- Token tracking
- Logging infrastructure

**Mocked:**
- LLM API calls (via recorded responses)
- File system I/O (when not essential)
- External service calls

---
*Analysis date: 2026-04-18*
