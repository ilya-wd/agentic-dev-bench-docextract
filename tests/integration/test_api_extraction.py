"""API integration tests using recorded LLM responses."""

import sqlite3
import uuid
from unittest.mock import patch

from fastapi.testclient import TestClient

from docextract.pipeline.orchestrator import ExtractionError
from docextract.pipeline.validator import ValidationError


def test_api_extract_simple_invoice(api_client: TestClient) -> None:
    """Test end-to-end extraction via API with recorded response."""
    response = api_client.post(
        "/extract",
        json={
            "text": "INVOICE\nFrom: Acme Corporation\nInvoice #: INV-2024-0042\nTotal: $1,971.00"
        },
    )

    assert response.status_code == 200
    data = response.json()

    # Verify invoice fields
    assert data["invoice"]["vendor_name"] == "Acme Corporation"
    assert data["invoice"]["invoice_number"] == "INV-2024-0042"
    assert data["invoice"]["total_amount"] == 1971.0
    assert data["invoice"]["currency"] == "USD"

    # Verify metadata
    assert len(data["session_id"]) == 36  # UUID format
    assert uuid.UUID(data["session_id"])  # Valid UUID
    assert data["attempts"] == 1
    assert data["total_tokens"] == 550
    assert data["total_latency_ms"] > 0
    assert data["source"].endswith(".txt")


def test_api_token_tracking_records_to_db(api_client: TestClient, temp_token_db: str) -> None:
    """Test that API extractions are recorded in token tracking database."""
    response = api_client.post(
        "/extract",
        json={"text": "INVOICE\nFrom: Acme Corporation\nTotal: $1,971.00"},
    )

    assert response.status_code == 200
    data = response.json()
    session_id = data["session_id"]

    # Query token tracking database
    with sqlite3.connect(temp_token_db) as conn:
        rows = conn.execute(
            "SELECT caller, session_id, total_tokens FROM token_usage WHERE session_id = ?",
            (session_id,),
        ).fetchall()

    assert len(rows) == 1
    caller, stored_session_id, total_tokens = rows[0]
    assert "extraction" in caller
    assert stored_session_id == session_id
    assert total_tokens == 550


def test_api_error_empty_text(api_client: TestClient) -> None:
    """Test API returns 400 for empty text input."""
    response = api_client.post("/extract", json={"text": ""})

    assert response.status_code == 400
    data = response.json()
    assert "empty" in data["detail"].lower()


def test_api_error_validation_failure(api_client: TestClient) -> None:
    """Test API returns 422 for validation errors."""
    from docextract.web.app import orchestrator

    # Mock orchestrator to raise ValidationError
    with patch.object(
        orchestrator,
        "extract",
        side_effect=ValidationError("Invalid invoice format - missing vendor_name"),
    ):
        response = api_client.post(
            "/extract",
            json={"text": "Invalid document content"},
        )

    assert response.status_code == 422
    data = response.json()
    assert data["detail"]["error"] == "Validation failed"
    assert "Invalid invoice format" in data["detail"]["message"]


def test_api_error_extraction_failure(api_client: TestClient) -> None:
    """Test API returns 500 for extraction errors."""
    from docextract.web.app import orchestrator

    # Mock orchestrator to raise ExtractionError
    with patch.object(
        orchestrator,
        "extract",
        side_effect=ExtractionError("Max retries exceeded"),
    ):
        response = api_client.post(
            "/extract",
            json={"text": "Some document text"},
        )

    assert response.status_code == 500
    data = response.json()
    assert data["detail"]["error"] == "Extraction failed"
    assert "Max retries exceeded" in data["detail"]["message"]


def test_web_page_loads(api_client: TestClient) -> None:
    """Smoke test: verify web UI page loads successfully."""
    response = api_client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")

    html_content = response.text
    assert "<textarea" in html_content
    assert "DocExtract" in html_content
    assert "Extract Invoice Data" in html_content
