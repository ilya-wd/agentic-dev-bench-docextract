# Technical Concerns

**Analysis Date:** 2026-04-18

## Tech Debt

### Intentional Design Choices

**String Normalization Deferred (ADR-004)**
- **Status:** Intentional technical debt
- **Location:** `src/docextract/schemas/` — Pydantic models
- **Issue:** No custom validators for string field normalization (strip, lowercase, etc.)
- **Rationale:** Deferred to focus on core extraction; normalization belongs in post-processing
- **Impact:** Extracted strings may have inconsistent whitespace or casing
- **Remediation:** Add normalization layer when needed; documented in ADR

**Synchronous-Only Architecture**
- **Status:** Intentional architectural constraint
- **Location:** Entire codebase (no async/await anywhere)
- **Issue:** Cannot leverage async I/O for concurrent LLM calls
- **Rationale:** Simplicity prioritized over throughput; async adds significant complexity
- **Impact:** Sequential processing only; slower for batch operations
- **Remediation:** If async needed, requires architectural change (ADR required)

### Architectural Limitations

**Hardcoded Schema Per Domain**
- **Location:** `src/docextract/schemas/invoice.py`, `src/docextract/prompts/`
- **Issue:** Adding new extraction target requires code changes
- **Impact:** No runtime schema configuration
- **Future Work:** Consider schema registry or dynamic schema loading

**JSON Extraction Brittleness**
- **Location:** `src/docextract/pipeline/validator.py`
- **Issue:** LLM JSON output may not perfectly match Pydantic schema
- **Current Mitigation:** Retry loop with validation
- **Concern:** Excessive retries on schema mismatches waste tokens
- **Monitoring:** Track retry rates in production

## Known Bugs

### API Key Validation Gap

**File:** `src/docextract/llm/openai_provider.py:__init__`
- **Issue:** API key validation happens on first API call, not during initialization
- **Impact:** Invalid keys fail late, not at startup
- **Severity:** Medium — poor error UX
- **Workaround:** Validate key in `__init__` before storing
- **Fix:** Add upfront key validation (ping or format check)

### Markdown Edge Cases

**File:** `src/docextract/tools/markdown_reader.py`
- **Issue:** Complex markdown (nested tables, code blocks with backticks) may parse incorrectly
- **Impact:** Extraction quality degrades on complex markdown
- **Severity:** Low — uncommon edge case
- **Test Coverage:** Insufficient edge case tests
- **Fix:** Add comprehensive markdown edge case tests; consider alternative parser

## Security Concerns

### API Key Exposure Risk

**Locations:**
- `src/docextract/llm/` — all providers
- `src/docextract/observability/logger.py` — logging

**Risk:** API keys could leak via:
- Logs (if prompts/responses logged with keys)
- Error messages (if exceptions expose keys)
- Debug output

**Current Mitigation:**
- Keys from environment variables only (no hardcoded keys)
- Structured logging (but no explicit key redaction)

**Recommendation:**
- Add explicit key redaction in logging
- Audit exception messages for key leakage
- Consider adding secrets scanner to CI

### Input Validation Missing

**File:** `src/docextract/cli.py`
- **Issue:** File paths not validated before reading
- **Risk:** Path traversal if file path comes from untrusted source
- **Severity:** Low — CLI tool, not web service
- **Current:** Relies on OS-level file permissions
- **Recommendation:** Add path validation for non-CLI use cases

### SQL Injection Vector (Mitigated)

**File:** `src/docextract/observability/tracker.py`
- **Issue:** Uses SQLite for token tracking
- **Status:** MITIGATED — No user input in SQL queries
- **Verification:** Confirmed all queries use parameterized statements or safe data
- **Monitoring:** Keep watch if database usage expands

## Performance Concerns

### Sequential Batch Processing

**File:** `src/docextract/pipeline/orchestrator.py`
- **Issue:** Documents processed one at a time, no parallelization
- **Impact:** Batch jobs run slower than necessary
- **Scale Limit:** Large batches (100+ documents) take significant time
- **Workaround:** External parallelization (multiple processes)
- **Future:** Consider async or multiprocessing for batch mode

### Redundant Document Text in Retries

**File:** `src/docextract/pipeline/orchestrator.py` retry loop
- **Issue:** Full document re-sent to LLM on each retry
- **Impact:** Retry costs same as original request (no prompt caching leverage)
- **Optimization Opportunity:** Leverage prompt caching if provider supports it
- **Anthropic Example:** Cache static prefix (instructions) separately from document

### SQLite Write Locks

**File:** `src/docextract/observability/tracker.py`
- **Issue:** SQLite write locks could block concurrent processes
- **Impact:** Multiple extraction processes may serialize on token tracking writes
- **Current Scale:** Not an issue for single-process use
- **Future Risk:** Concurrent usage requires different database approach

## Fragile Areas

### Retry Loop Logic

**File:** `src/docextract/pipeline/orchestrator.py` lines ~40-60
- **Why Fragile:** Complex state machine with multiple exit conditions
- **Edge Cases:** Partial success, validation errors, transient failures
- **Test Coverage:** Integration tests cover happy path, some error cases
- **Improvement Needed:** More unit tests for retry state transitions

### JSON Schema Serialization

**File:** `src/docextract/prompts/invoice_extraction.py`
- **Why Fragile:** Pydantic schema → JSON Schema → prompt string
- **Risk:** Schema changes may break prompt formatting
- **Current:** Manual review of generated prompts
- **Improvement:** Automated tests comparing schema versions

### Test Fixtures

**File:** `tests/fixtures/recorded_responses/`
- **Why Fragile:** Brittle coupling between test and fixture data
- **Risk:** Schema changes invalidate all recorded responses
- **Maintenance:** Fixtures must be re-recorded after schema changes
- **Process:** `DOCEXTRACT_RECORD=1` to refresh
- **Improvement:** Version fixtures by schema hash

## Scaling Limits

### Single-Threaded Execution

**Limitation:** No parallelism within a single process
- **Constraint:** Python GIL + synchronous design
- **Workaround:** Run multiple processes for batch jobs
- **Impact:** Single document extraction fast; batch extraction slow

### SQLite Concurrency

**Limitation:** SQLite write serialization
- **Constraint:** Database-level locking
- **Current:** Non-issue for single process
- **Future:** Multi-process usage needs PostgreSQL or similar

### Memory-Bound Document Loading

**File:** `src/docextract/tools/` readers
- **Limitation:** Full document loaded into memory
- **Impact:** Large documents (multi-MB) consume memory
- **Current:** Text/markdown documents typically small
- **Future:** PDF support may require streaming approach

## Test Coverage Gaps

### Markdown Reader Edge Cases

**Missing Tests:**
- Deeply nested lists
- Code blocks with triple backticks in content
- Tables with complex formatting
- Malformed markdown (unclosed tags)

**Impact:** Unknown behavior on edge cases
**Priority:** Medium — add before production use

### Batch Error Recovery

**Missing Tests:**
- Partial batch failure scenarios
- Retry exhaustion in batch context
- Token limit exceeded mid-batch

**Impact:** Uncertain batch reliability
**Priority:** High if batch processing is critical

### JSON Extraction Robustness

**Missing Tests:**
- LLM returns valid JSON but wrong schema
- LLM returns markdown-wrapped JSON
- LLM returns multiple JSON objects
- LLM returns JSON with comments

**Impact:** Unknown retry behavior on schema mismatches
**Priority:** High — add before expanding schema variety

---
*Analysis date: 2026-04-18*
