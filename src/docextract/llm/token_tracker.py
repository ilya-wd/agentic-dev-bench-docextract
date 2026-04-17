import os
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from docextract.llm.base import LLMClient, LLMResponse

_DEFAULT_DB_PATH = ".eval/tokens.db"

# Approximate per-token prices (USD) for cost estimation
_COST_PER_INPUT_TOKEN: dict[str, float] = {
    "gpt-5.4-mini": 0.00000075,
    "gpt-5.4-nano": 0.00000020,
}
_DEFAULT_COST_PER_INPUT_TOKEN = 0.000001
_OUTPUT_COST_MULTIPLIER = 6.0


class TokenTracker(LLMClient):
    """Wraps any LLMClient and records token usage to SQLite."""

    def __init__(self, inner: LLMClient, db_path: str | None = None) -> None:
        self._inner = inner
        self._db_path = Path(db_path or os.environ.get(
            "DOCEXTRACT_TOKEN_DB", _DEFAULT_DB_PATH))
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self._db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS token_usage (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    provider TEXT NOT NULL,
                    model TEXT NOT NULL,
                    input_tokens INTEGER NOT NULL,
                    output_tokens INTEGER NOT NULL,
                    total_tokens INTEGER NOT NULL,
                    latency_ms REAL NOT NULL,
                    caller TEXT NOT NULL,
                    session_id TEXT NOT NULL
                )
            """)
            conn.commit()

    def complete(
        self,
        system_prompt: str,
        user_prompt: str,
        caller: str = "unknown",
        session_id: str = "",
        **kwargs: object,
    ) -> LLMResponse:
        response = self._inner.complete(system_prompt, user_prompt, **kwargs)
        self._record(response, caller=caller, session_id=session_id)
        return response

    def _record(self, response: LLMResponse, caller: str, session_id: str) -> None:
        timestamp = datetime.now(UTC).isoformat()
        with sqlite3.connect(self._db_path) as conn:
            conn.execute(
                """
                INSERT INTO token_usage
                    (timestamp, provider, model, input_tokens, output_tokens,
                     total_tokens, latency_ms, caller, session_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    timestamp,
                    response.provider,
                    response.model,
                    response.input_tokens,
                    response.output_tokens,
                    response.total_tokens,
                    response.latency_ms,
                    caller,
                    session_id,
                ),
            )
            conn.commit()

    def get_session_summary(self, session_id: str) -> dict[str, object]:
        with sqlite3.connect(self._db_path) as conn:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) as call_count,
                    SUM(input_tokens) as total_input,
                    SUM(output_tokens) as total_output,
                    SUM(total_tokens) as total_tokens,
                    model
                FROM token_usage
                WHERE session_id = ?
                GROUP BY session_id
                """,
                (session_id,),
            ).fetchone()

        if row is None:
            return {
                "session_id": session_id,
                "call_count": 0,
                "total_input_tokens": 0,
                "total_output_tokens": 0,
                "total_tokens": 0,
                "estimated_cost_usd": 0.0,
            }

        call_count, total_input, total_output, total_tokens, model = row
        input_price = _COST_PER_INPUT_TOKEN.get(
            model or "", _DEFAULT_COST_PER_INPUT_TOKEN)
        output_price = input_price * _OUTPUT_COST_MULTIPLIER
        estimated_cost = (total_input or 0) * input_price + \
            (total_output or 0) * output_price

        return {
            "session_id": session_id,
            "call_count": call_count,
            "total_input_tokens": total_input or 0,
            "total_output_tokens": total_output or 0,
            "total_tokens": total_tokens or 0,
            "estimated_cost_usd": round(estimated_cost, 6),
        }

    def get_recent_sessions(self, limit: int = 10) -> list[dict[str, object]]:
        with sqlite3.connect(self._db_path) as conn:
            rows = conn.execute(
                """
                SELECT
                    session_id,
                    COUNT(*) as call_count,
                    SUM(total_tokens) as total_tokens,
                    MIN(timestamp) as started_at,
                    model
                FROM token_usage
                GROUP BY session_id
                ORDER BY started_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        results = []
        for session_id, call_count, total_tokens, started_at, model in rows:
            results.append(
                {
                    "session_id": session_id,
                    "call_count": call_count,
                    "total_tokens": total_tokens or 0,
                    "started_at": started_at,
                    "model": model,
                }
            )
        return results

    def get_provider_name(self) -> str:
        return self._inner.get_provider_name()
