import os
import tempfile
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from docextract.llm.openai_provider import OpenAIProvider
from docextract.llm.token_tracker import TokenTracker
from docextract.pipeline.orchestrator import ExtractionError, Orchestrator
from docextract.tools.markdown_reader import MarkdownReader
from docextract.tools.text_reader import TextReader

app = FastAPI(title="DocExtract API", version="0.1.0")


class ExtractionRequest(BaseModel):
    text: str


class ExtractionResponse(BaseModel):
    invoice: dict[str, Any]
    session_id: str
    attempts: int
    total_tokens: int


# Build orchestrator with token tracking (matches CLI pattern)
_READERS = {
    ".txt": TextReader(),
    ".md": MarkdownReader(),
}
provider = OpenAIProvider()
tracker = TokenTracker(provider)
orchestrator = Orchestrator(client=tracker, readers=_READERS, max_retries=2)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"status": "ok"}


@app.post("/extract", response_model=ExtractionResponse)
def extract_endpoint(request: ExtractionRequest) -> ExtractionResponse:
    """Extract structured data from document text."""
    try:
        # Write text to temp file for Orchestrator (it expects file path)
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write(request.text)
            temp_path = f.name

        try:
            result = orchestrator.extract(temp_path)
            return ExtractionResponse(
                invoice=result.invoice.model_dump(),
                session_id=result.session_id,
                attempts=result.attempts,
                total_tokens=result.total_tokens,
            )
        finally:
            os.unlink(temp_path)
    except ExtractionError as exc:
        raise HTTPException(status_code=500, detail=str(exc))
