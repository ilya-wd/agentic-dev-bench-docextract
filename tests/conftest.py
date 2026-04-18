"""Shared fixtures and RecordedLLMClient for all tests."""

from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from docextract.llm.base import LLMClient, LLMResponse
from docextract.llm.token_tracker import TokenTracker
from docextract.pipeline.orchestrator import Orchestrator
from docextract.tools.markdown_reader import MarkdownReader
from docextract.tools.text_reader import TextReader

FIXTURES_DIR = Path(__file__).parent / "fixtures"
RECORDED_DIR = FIXTURES_DIR / "recorded_responses"
DOCUMENTS_DIR = FIXTURES_DIR / "documents"

_READERS = {
    ".txt": TextReader(),
    ".md": MarkdownReader(),
}


class RecordedLLMClient(LLMClient):
    """LLM client that replays pre-recorded interactions from a fixture file.

    In record mode (DOCEXTRACT_RECORD=1) it proxies to a real client and saves responses.
    """

    def __init__(self, fixture_path: Path) -> None:
        data = json.loads(fixture_path.read_text(encoding="utf-8"))
        self._interactions: deque[dict[str, Any]] = deque(data["interactions"])
        self._fixture_path = fixture_path
        self._metadata = data.get("metadata", {})

    def complete(
        self,
        system_prompt: str,
        user_prompt: str,
        caller: str = "unknown",
        session_id: str = "",
        **kwargs: object,
    ) -> LLMResponse:
        if not self._interactions:
            raise RuntimeError(
                f"RecordedLLMClient ran out of interactions in {self._fixture_path}. "
                "Add more interactions or check your test setup."
            )
        interaction = self._interactions.popleft()
        resp = interaction["response"]
        return LLMResponse(
            content=resp["content"],
            model=resp["model"],
            input_tokens=resp["input_tokens"],
            output_tokens=resp["output_tokens"],
            total_tokens=resp["total_tokens"],
            latency_ms=resp["latency_ms"],
            provider=resp["provider"],
        )

    def get_provider_name(self) -> str:
        return self._metadata.get("provider", "recorded")


def load_recorded_client(fixture_name: str) -> RecordedLLMClient:
    """Load a RecordedLLMClient for the given fixture filename (without .json)."""
    path = RECORDED_DIR / f"{fixture_name}.json"
    if not path.exists():
        raise FileNotFoundError(f"No fixture at {path}")
    return RecordedLLMClient(path)


# ---------------------------------------------------------------------------
# Pytest fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def temp_token_db(tmp_path: Path) -> str:
    """Provide a temporary SQLite database path for token tracking."""
    return str(tmp_path / "test_tokens.db")


@pytest.fixture
def simple_pipeline(temp_token_db: str) -> Orchestrator:
    """Pipeline wired with simple_invoice_extraction fixture."""
    recorded = load_recorded_client("simple_invoice_extraction")
    tracker = TokenTracker(recorded, db_path=temp_token_db)
    return Orchestrator(client=tracker, readers=_READERS)


@pytest.fixture
def messy_pipeline(temp_token_db: str) -> Orchestrator:
    """Pipeline wired with messy_invoice_extraction fixture."""
    recorded = load_recorded_client("messy_invoice_extraction")
    tracker = TokenTracker(recorded, db_path=temp_token_db)
    return Orchestrator(client=tracker, readers=_READERS)


@pytest.fixture
def multi_item_pipeline(temp_token_db: str) -> Orchestrator:
    """Pipeline wired with multi_item_invoice_extraction fixture."""
    recorded = load_recorded_client("multi_item_invoice_extraction")
    tracker = TokenTracker(recorded, db_path=temp_token_db)
    return Orchestrator(client=tracker, readers=_READERS)


@pytest.fixture
def retry_pipeline(temp_token_db: str) -> Orchestrator:
    """Pipeline wired with validation_failure_then_success fixture."""
    recorded = load_recorded_client("validation_failure_then_success")
    tracker = TokenTracker(recorded, db_path=temp_token_db)
    return Orchestrator(client=tracker, readers=_READERS)


@pytest.fixture
def exhausted_pipeline(temp_token_db: str) -> Orchestrator:
    """Pipeline wired with all_retries_exhausted fixture (max_retries=2)."""
    recorded = load_recorded_client("all_retries_exhausted")
    tracker = TokenTracker(recorded, db_path=temp_token_db)
    return Orchestrator(client=tracker, readers=_READERS, max_retries=2)


@pytest.fixture
def api_client(temp_token_db: str, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    """Provide FastAPI test client with mocked orchestrator using recorded responses."""
    from docextract.web.app import app, orchestrator

    # Replace orchestrator's client with recorded client
    recorded = load_recorded_client("api_simple_invoice")
    tracker = TokenTracker(recorded, db_path=temp_token_db)
    monkeypatch.setattr(orchestrator, "client", tracker)

    return TestClient(app)
