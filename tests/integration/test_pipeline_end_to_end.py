"""End-to-end integration tests using recorded LLM responses."""

import sqlite3

import pytest

from docextract.pipeline.orchestrator import ExtractionResult, Orchestrator
from tests.conftest import DOCUMENTS_DIR


def test_extract_simple_invoice(simple_pipeline: Orchestrator) -> None:
    result = simple_pipeline.extract(str(DOCUMENTS_DIR / "simple_invoice.txt"))

    assert isinstance(result, ExtractionResult)
    assert result.invoice.vendor_name == "Acme Corporation"
    assert result.invoice.invoice_number == "INV-2024-0042"
    assert result.invoice.total_amount == 1971.0
    assert result.invoice.currency == "USD"
    assert len(result.invoice.line_items) == 3


def test_extract_messy_invoice(messy_pipeline: Orchestrator) -> None:
    result = messy_pipeline.extract(str(DOCUMENTS_DIR / "messy_invoice.txt"))

    assert result.invoice.vendor_name == "greenleaf supplies"
    assert result.invoice.invoice_number == "87-B"
    assert result.invoice.due_date is None
    assert result.invoice.tax_amount is None
    assert result.invoice.total_amount == 235.0
    assert len(result.invoice.line_items) == 3


def test_extract_multi_item_invoice(multi_item_pipeline: Orchestrator) -> None:
    result = multi_item_pipeline.extract(str(DOCUMENTS_DIR / "multi_item_invoice.txt"))

    assert result.invoice.currency == "EUR"
    assert len(result.invoice.line_items) == 10
    assert result.invoice.total_amount == pytest.approx(615.23, abs=0.01)


def test_extraction_result_metadata(simple_pipeline: Orchestrator) -> None:
    result = simple_pipeline.extract(str(DOCUMENTS_DIR / "simple_invoice.txt"))

    assert result.session_id != ""
    assert len(result.session_id) == 36  # UUID4 format
    assert result.attempts == 1
    assert result.total_tokens == 550
    assert result.total_latency_ms > 0
    assert result.source.endswith("simple_invoice.txt")


def test_token_tracking_records_to_db(simple_pipeline: Orchestrator, temp_token_db: str) -> None:
    result = simple_pipeline.extract(str(DOCUMENTS_DIR / "simple_invoice.txt"))

    with sqlite3.connect(temp_token_db) as conn:
        rows = conn.execute(
            "SELECT caller, session_id FROM token_usage WHERE session_id = ?",
            (result.session_id,),
        ).fetchall()

    assert len(rows) == 1
    callers = {r[0] for r in rows}
    assert "extraction" in callers


def test_logging_output_structure(
    simple_pipeline: Orchestrator, caplog: pytest.LogCaptureFixture
) -> None:
    import logging

    with caplog.at_level(logging.INFO):
        result = simple_pipeline.extract(str(DOCUMENTS_DIR / "simple_invoice.txt"))

    log_output = caplog.text

    assert result.session_id in log_output
    assert "extraction_start" in log_output
    assert "document_read" in log_output
    assert "validation_success" in log_output
