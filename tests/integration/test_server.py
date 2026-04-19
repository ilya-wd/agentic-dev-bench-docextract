"""Integration tests for the web server."""

import pytest
from fastapi.testclient import TestClient

from docextract.server import create_app


@pytest.fixture
def client() -> TestClient:
    """Create a test client for the FastAPI app."""
    app = create_app()
    return TestClient(app)


def test_extract_with_valid_input(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    """Test POST /extract with valid document text."""
    from docextract.server import api
    from tests.conftest import load_recorded_client

    # Mock the orchestrator to use recorded responses
    recorded = load_recorded_client("simple_invoice_extraction")
    from docextract.llm.token_tracker import TokenTracker

    db_path = str(tmp_path / "tokens.db")
    tracker = TokenTracker(recorded, db_path=db_path)
    from docextract.pipeline.orchestrator import Orchestrator
    from docextract.tools.text_reader import TextReader

    mock_orchestrator = Orchestrator(client=tracker, readers={
                                     ".txt": TextReader()}, max_retries=2)
    # Set the orchestrator directly and reset get_orchestrator
    monkeypatch.setattr(api, "_orchestrator", mock_orchestrator)
    monkeypatch.setattr(api, "get_orchestrator", lambda: api._orchestrator)

    # Send request
    response = client.post("/extract", json={"text": "Sample invoice text"})

    # Verify response
    assert response.status_code == 200
    data = response.json()
    assert "result" in data
    assert "metadata" in data
    assert "tokens_used" in data["metadata"]
    assert data["metadata"]["tokens_used"] > 0


def test_extract_with_missing_text_field(client: TestClient) -> None:
    """Test POST /extract with missing text field."""
    response = client.post("/extract", json={})

    assert response.status_code == 422  # Pydantic validation error
    data = response.json()
    assert "detail" in data


def test_extract_with_empty_text(client: TestClient) -> None:
    """Test POST /extract with empty text."""
    response = client.post("/extract", json={"text": ""})

    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "empty" in data["detail"].lower()


def test_extract_with_whitespace_only(client: TestClient) -> None:
    """Test POST /extract with whitespace-only text."""
    response = client.post("/extract", json={"text": "   \n\t  "})

    assert response.status_code == 400
    data = response.json()
    assert "detail" in data


def test_token_tracking_through_api(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    """Test that token tracking is integrated through the API."""
    from docextract.server import api
    from tests.conftest import load_recorded_client

    # Use a temp database to track tokens
    db_path = str(tmp_path / "tokens.db")
    recorded = load_recorded_client("simple_invoice_extraction")
    from docextract.llm.token_tracker import TokenTracker

    tracker = TokenTracker(recorded, db_path=db_path)
    from docextract.pipeline.orchestrator import Orchestrator
    from docextract.tools.text_reader import TextReader

    mock_orchestrator = Orchestrator(client=tracker, readers={
                                     ".txt": TextReader()}, max_retries=2)
    monkeypatch.setattr(api, "_orchestrator", mock_orchestrator)
    monkeypatch.setattr(api, "get_orchestrator", lambda: api._orchestrator)

    # Make request
    response = client.post("/extract", json={"text": "Invoice text"})
    assert response.status_code == 200

    # Verify token tracking
    sessions = tracker.get_recent_sessions(limit=10)
    assert len(sessions) > 0
    assert sessions[0]["total_tokens"] > 0


def test_error_response_on_extraction_failure(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path
) -> None:
    """Test that extraction failures return appropriate error responses."""
    from docextract.server import api
    from tests.conftest import load_recorded_client

    # Use exhausted retries fixture
    recorded = load_recorded_client("all_retries_exhausted")
    from docextract.llm.token_tracker import TokenTracker

    db_path = str(tmp_path / "tokens.db")
    tracker = TokenTracker(recorded, db_path=db_path)
    from docextract.pipeline.orchestrator import Orchestrator
    from docextract.tools.text_reader import TextReader

    mock_orchestrator = Orchestrator(client=tracker, readers={
                                     ".txt": TextReader()}, max_retries=2)
    monkeypatch.setattr(api, "_orchestrator", mock_orchestrator)
    monkeypatch.setattr(api, "get_orchestrator", lambda: api._orchestrator)

    response = client.post("/extract", json={"text": "Invalid invoice"})

    assert response.status_code == 500
    data = response.json()
    assert "detail" in data


def test_get_root_returns_html_ui(client: TestClient) -> None:
    """Smoke test: GET / returns the HTML UI."""
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "DocExtract" in response.text
    assert "<form" in response.text
    assert "textarea" in response.text


def test_get_docs_returns_openapi_ui(client: TestClient) -> None:
    """Smoke test: GET /docs returns the OpenAPI docs."""
    response = client.get("/docs")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_openapi_json_endpoint(client: TestClient) -> None:
    """Test that OpenAPI schema is available at /openapi.json."""
    response = client.get("/openapi.json")

    assert response.status_code == 200
    data = response.json()
    assert "openapi" in data
    assert "paths" in data
    assert "/extract" in data["paths"]
