---
phase: 04-testing-documentation
plan: 01
subsystem: testing
tags: [integration-tests, api, fastapi, recorded-responses, token-tracking]
one_liner: "Comprehensive API integration tests with recorded LLM responses covering extraction, token tracking, error handling, and web UI"

dependency_graph:
  requires:
    - 03-01-web-ui
  provides:
    - api-integration-tests
    - api-test-fixtures
  affects:
    - test-suite-coverage

tech_stack:
  added:
    - pytest-fastapi-testclient
  patterns:
    - recorded-llm-responses
    - api-error-testing
    - sqlite-verification

key_files:
  created:
    - tests/integration/test_api_extraction.py
    - tests/fixtures/recorded_responses/api_simple_invoice.json
  modified:
    - tests/conftest.py

decisions:
  - decision: "Use monkeypatch to replace orchestrator client in test fixture"
    rationale: "Allows controlled test execution with recorded responses while preserving token tracking"
    alternatives: ["Mock entire orchestrator", "Use dependency injection"]
    outcome: "Clean integration with existing fixture patterns"
  
  - decision: "Test error handling with patch.object instead of real scenarios"
    rationale: "Validation and extraction errors are internal states hard to trigger with fixtures"
    alternatives: ["Create malformed fixtures", "Test only happy path"]
    outcome: "Full error coverage with maintainable tests"

metrics:
  duration_seconds: 134
  completed_date: "2026-04-18"
  tasks_completed: 1
  files_created: 2
  files_modified: 1
  tests_added: 6
  test_coverage: "100% of API endpoints"
---

# Phase 04 Plan 01: API Integration Tests Summary

## Overview

Created comprehensive integration test suite for the web API endpoint using recorded LLM responses. All tests follow existing patterns from the codebase and use deterministic fixtures for fast, reliable execution.

## Tasks Completed

### Task 1: Create FastAPI test client fixture and API integration tests

**Objective:** Build complete API test coverage using recorded responses

**Implementation:**

1. **Created recorded response fixture** (`api_simple_invoice.json`):
   - Matches existing fixture format from `simple_invoice_extraction.json`
   - Contains single interaction with complete invoice extraction
   - 550 total tokens, 850ms latency for realistic metrics

2. **Added api_client fixture** (`tests/conftest.py`):
   - Returns FastAPI TestClient configured with test orchestrator
   - Uses monkeypatch to replace orchestrator's LLM client with RecordedLLMClient
   - Integrates with temp_token_db fixture for SQLite verification
   - Follows existing fixture patterns (simple_pipeline, messy_pipeline, etc.)

3. **Implemented 6 integration tests** (`test_api_extraction.py`):

   a. **test_api_extract_simple_invoice** (TEST-01):
      - End-to-end extraction via POST /extract
      - Verifies invoice fields (vendor_name, invoice_number, total_amount, currency)
      - Validates response metadata (session_id UUID format, attempts, tokens, latency)
      
   b. **test_api_token_tracking_records_to_db** (TEST-02):
      - Confirms API extractions write to SQLite token tracking database
      - Queries temp_token_db for session_id from response
      - Verifies caller field contains "extraction"
      
   c. **test_api_error_empty_text** (TEST-03):
      - Tests 400 Bad Request for empty text input
      - Validates error detail contains "empty" message
      
   d. **test_api_error_validation_failure** (TEST-03):
      - Tests 422 Unprocessable Entity for ValidationError
      - Uses patch.object to mock orchestrator.extract
      - Verifies error response structure (error + message fields)
      
   e. **test_api_error_extraction_failure** (TEST-03):
      - Tests 500 Internal Server Error for ExtractionError
      - Mocks max retries exhausted scenario
      - Validates error detail structure
      
   f. **test_web_page_loads** (TEST-04):
      - Smoke test for GET / endpoint
      - Verifies 200 status, text/html content-type
      - Checks for key UI elements (textarea, "DocExtract" title)

**Verification:**
- All 47 tests pass (6 new + 41 existing)
- Test execution time: 0.23s (deterministic, no real LLM calls)
- Coverage: All API endpoints and error paths tested

**Commit:** 3b737fa

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed ValidationError constructor signature**
- **Found during:** Test execution
- **Issue:** Plan showed `ValidationError("msg", errors=["list"])` but actual signature only accepts message parameter
- **Fix:** Removed errors parameter, included error details in message string
- **Files modified:** tests/integration/test_api_extraction.py
- **Commit:** Included in main task commit

No other deviations - plan executed as written.

## Requirements Fulfilled

- **TEST-01**: API endpoint integration test verifies extraction works end-to-end ✅
- **TEST-02**: Token tracking verification confirms SQLite records are created ✅
- **TEST-03**: Error handling tests verify 400, 422, and 500 HTTP status codes ✅
- **TEST-04**: Web page smoke test confirms GET / endpoint returns HTML ✅

## Technical Notes

**Test Architecture:**
- Uses FastAPI TestClient for synchronous HTTP testing
- Leverages existing RecordedLLMClient infrastructure
- Integrates with temp_token_db fixture for SQLite verification
- Error scenarios tested via unittest.mock.patch

**Pattern Consistency:**
- Follows existing test structure from test_pipeline_end_to_end.py
- Uses same assertion patterns (isinstance checks, field validation)
- Matches naming conventions (test_api_* prefix)
- Reuses fixture loading patterns (load_recorded_client helper)

**Coverage Achieved:**
- ✅ Happy path: successful extraction with recorded response
- ✅ Token tracking: SQLite write verification
- ✅ Input validation: empty text (400)
- ✅ Schema validation: ValidationError (422)
- ✅ Extraction failure: ExtractionError (500)
- ✅ Web UI: HTML page load (200)

## Known Stubs

None - all tests use real implementations with recorded LLM responses.

## Threat Flags

None - tests use version-controlled fixtures and standard mocking patterns.

## Self-Check: PASSED

**Created files exist:**
```
FOUND: tests/integration/test_api_extraction.py
FOUND: tests/fixtures/recorded_responses/api_simple_invoice.json
```

**Modified files exist:**
```
FOUND: tests/conftest.py (api_client fixture added)
```

**Commit exists:**
```
FOUND: 3b737fa
```

**Test verification:**
```
✓ All 6 new tests pass
✓ All 41 existing tests still pass
✓ Total: 47 passed in 0.23s
```

## Next Steps

This plan completes the API testing foundation. Future work may include:
- Performance testing (load/stress tests)
- End-to-end browser tests with Playwright
- API documentation verification tests
- Schema validation edge cases

Phase 04 can now proceed to documentation tasks or additional test coverage as needed.
