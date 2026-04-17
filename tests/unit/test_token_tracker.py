"""Unit tests for token tracking — no LLM API calls."""

from pathlib import Path

from docextract.llm.base import LLMClient, LLMResponse
from docextract.llm.token_tracker import TokenTracker


class _FixedClient(LLMClient):
    """Returns a hardcoded response for testing."""

    def __init__(self, response: LLMResponse) -> None:
        self._response = response

    def complete(self, system_prompt: str, user_prompt: str, **kwargs: object) -> LLMResponse:
        return self._response

    def get_provider_name(self) -> str:
        return "test"


_SAMPLE_RESPONSE = LLMResponse(
    content='{"result": "ok"}',
    model="gpt-4o-mini",
    input_tokens=100,
    output_tokens=50,
    total_tokens=150,
    latency_ms=500.0,
    provider="openai",
)


def test_tracker_records_to_sqlite(tmp_path: Path) -> None:
    db = str(tmp_path / "tokens.db")
    tracker = TokenTracker(_FixedClient(_SAMPLE_RESPONSE), db_path=db)

    tracker.complete("sys", "user", caller="extraction", session_id="sess-1")

    import sqlite3

    with sqlite3.connect(db) as conn:
        rows = conn.execute("SELECT * FROM token_usage").fetchall()
    assert len(rows) == 1
    row = rows[0]
    # row columns: id, timestamp, provider, model, in/out/total tokens, latency_ms, caller, session
    assert row[2] == "openai"
    assert row[3] == "gpt-4o-mini"
    assert row[4] == 100  # input_tokens
    assert row[5] == 50  # output_tokens
    assert row[6] == 150  # total_tokens
    assert row[8] == "extraction"
    assert row[9] == "sess-1"


def test_session_summary_aggregation(tmp_path: Path) -> None:
    db = str(tmp_path / "tokens.db")
    tracker = TokenTracker(_FixedClient(_SAMPLE_RESPONSE), db_path=db)

    tracker.complete("sys", "user", caller="extraction", session_id="sess-A")
    tracker.complete("sys", "user", caller="retry_1", session_id="sess-A")

    summary = tracker.get_session_summary("sess-A")
    assert summary["call_count"] == 2
    assert summary["total_input_tokens"] == 200
    assert summary["total_output_tokens"] == 100
    assert summary["total_tokens"] == 300


def test_tracker_passes_through_response(tmp_path: Path) -> None:
    db = str(tmp_path / "tokens.db")
    tracker = TokenTracker(_FixedClient(_SAMPLE_RESPONSE), db_path=db)

    result = tracker.complete("sys", "user", caller="extraction", session_id="sess-B")

    assert result.content == _SAMPLE_RESPONSE.content
    assert result.input_tokens == _SAMPLE_RESPONSE.input_tokens
    assert result.output_tokens == _SAMPLE_RESPONSE.output_tokens
    assert result.total_tokens == _SAMPLE_RESPONSE.total_tokens
    assert result.model == _SAMPLE_RESPONSE.model
    assert result.provider == _SAMPLE_RESPONSE.provider
