"""Tests for validation failure → retry → success behavior."""

import sqlite3

import pytest

from docextract.pipeline.orchestrator import ExtractionError, Orchestrator
from tests.conftest import DOCUMENTS_DIR


def test_retry_on_validation_failure(retry_pipeline: Orchestrator, temp_token_db: str) -> None:
    result = retry_pipeline.extract(str(DOCUMENTS_DIR / "simple_invoice.txt"))

    # Succeeded on second attempt (after 1 retry)
    assert result.attempts == 2
    assert result.invoice.vendor_name == "Acme Corporation"


def test_max_retries_exhausted(exhausted_pipeline: Orchestrator) -> None:
    with pytest.raises(ExtractionError) as exc_info:
        exhausted_pipeline.extract(str(DOCUMENTS_DIR / "simple_invoice.txt"))
    assert "attempt" in str(exc_info.value).lower()


def test_retry_prompt_includes_error(
    retry_pipeline: Orchestrator,
    temp_token_db: str,
    caplog: pytest.LogCaptureFixture,
) -> None:
    import logging

    with caplog.at_level(logging.WARNING):
        retry_pipeline.extract(str(DOCUMENTS_DIR / "simple_invoice.txt"))

    # The retry log entry should mention the validation failure
    assert "validation_failure" in caplog.text


def test_retry_increments_caller_label(retry_pipeline: Orchestrator, temp_token_db: str) -> None:
    result = retry_pipeline.extract(str(DOCUMENTS_DIR / "simple_invoice.txt"))

    with sqlite3.connect(temp_token_db) as conn:
        rows = conn.execute(
            "SELECT caller FROM token_usage WHERE session_id = ? ORDER BY id",
            (result.session_id,),
        ).fetchall()

    callers = [r[0] for r in rows]
    assert callers[0] == "extraction"
    assert callers[1] == "retry_1"
