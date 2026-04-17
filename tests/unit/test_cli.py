"""Unit tests for the CLI using Click's test runner."""

import json
from datetime import date
from unittest.mock import MagicMock, patch

from click.testing import CliRunner

from docextract.cli import cli
from docextract.pipeline.orchestrator import ExtractionResult
from docextract.schemas.invoice import Invoice, LineItem

_SAMPLE_INVOICE = Invoice(
    vendor_name="Acme Corp",
    invoice_number="INV-001",
    invoice_date=date(2024, 1, 15),
    due_date=None,
    line_items=[LineItem(description="Widget", quantity=1.0, unit_price=10.0, total=10.0)],
    subtotal=10.0,
    tax_amount=None,
    total_amount=10.0,
    currency="USD",
    notes=None,
)

_SAMPLE_RESULT = ExtractionResult(
    invoice=_SAMPLE_INVOICE,
    session_id="test-session-id",
    attempts=1,
    total_tokens=500,
    total_latency_ms=800.0,
    source="test.txt",
)


def test_extract_command_prints_json(tmp_path):
    doc = tmp_path / "test.txt"
    doc.write_text("invoice content", encoding="utf-8")

    runner = CliRunner()
    with patch("docextract.cli._build_orchestrator") as mock_build:
        mock_orch = MagicMock()
        mock_orch.extract.return_value = _SAMPLE_RESULT
        mock_build.return_value = mock_orch

        result = runner.invoke(cli, ["extract", str(doc)])

    assert result.exit_code == 0
    output = json.loads(result.output)
    assert output["vendor_name"] == "Acme Corp"


def test_extract_command_output_file(tmp_path):
    doc = tmp_path / "test.txt"
    doc.write_text("invoice content", encoding="utf-8")
    out_file = tmp_path / "result.json"

    runner = CliRunner()
    with patch("docextract.cli._build_orchestrator") as mock_build:
        mock_orch = MagicMock()
        mock_orch.extract.return_value = _SAMPLE_RESULT
        mock_build.return_value = mock_orch

        result = runner.invoke(cli, ["extract", str(doc), "--output", str(out_file)])

    assert result.exit_code == 0
    assert out_file.exists()
    data = json.loads(out_file.read_text())
    assert data["invoice_number"] == "INV-001"


def test_extract_command_error_exit(tmp_path):
    doc = tmp_path / "test.txt"
    doc.write_text("invoice content", encoding="utf-8")

    runner = CliRunner()
    with patch("docextract.cli._build_orchestrator") as mock_build:
        from docextract.pipeline.orchestrator import ExtractionError

        mock_orch = MagicMock()
        mock_orch.extract.side_effect = ExtractionError("failed")
        mock_build.return_value = mock_orch

        result = runner.invoke(cli, ["extract", str(doc)])

    assert result.exit_code == 1


def test_batch_command_processes_directory(tmp_path):
    (tmp_path / "a.txt").write_text("invoice a", encoding="utf-8")
    (tmp_path / "b.txt").write_text("invoice b", encoding="utf-8")

    runner = CliRunner()
    with patch("docextract.cli._build_orchestrator") as mock_build:
        mock_orch = MagicMock()
        mock_orch.extract.return_value = _SAMPLE_RESULT
        mock_build.return_value = mock_orch

        result = runner.invoke(cli, ["batch", str(tmp_path)])

    assert result.exit_code == 0
    assert "2 documents" in result.output or "Summary:" in result.output


def test_batch_command_invalid_directory():
    runner = CliRunner()
    result = runner.invoke(cli, ["batch", "/nonexistent/path"])
    assert result.exit_code == 1


def test_token_report_no_data(tmp_path):
    db_path = str(tmp_path / "empty.db")
    runner = CliRunner()

    import os

    with patch.dict(os.environ, {"DOCEXTRACT_TOKEN_DB": db_path}):
        result = runner.invoke(cli, ["token-report"])

    assert result.exit_code == 0
    assert "No token usage data found" in result.output
