"""REST API endpoints for document extraction."""

import os
import tempfile

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from docextract.llm.openai_provider import OpenAIProvider
from docextract.llm.token_tracker import TokenTracker
from docextract.pipeline.orchestrator import ExtractionError, Orchestrator
from docextract.tools.text_reader import TextReader

router = APIRouter()

# Global orchestrator reference (can be overridden in tests)
_orchestrator: Orchestrator | None = None


def get_orchestrator() -> Orchestrator:
    """Get or create the orchestrator instance."""
    global _orchestrator
    if _orchestrator is None:
        provider = OpenAIProvider()
        tracker = TokenTracker(provider)
        _orchestrator = Orchestrator(
            client=tracker,
            readers={".txt": TextReader()},
            max_retries=2,
        )
    return _orchestrator


class ExtractionRequest(BaseModel):
    """Request model for document extraction."""

    text: str = Field(..., description="Document text to extract data from")


class ExtractionResponse(BaseModel):
    """Response model for successful extraction."""

    result: dict = Field(..., description="Extracted invoice data")
    metadata: dict = Field(..., description="Extraction metadata (tokens used, etc.)")


class ErrorResponse(BaseModel):
    """Response model for errors."""

    error: str = Field(..., description="Error message")
    detail: str | None = Field(None, description="Additional error details")


@router.post(
    "/extract",
    response_model=ExtractionResponse,
    status_code=status.HTTP_200_OK,
    responses={
        400: {"model": ErrorResponse, "description": "Bad request (validation error)"},
        500: {"model": ErrorResponse, "description": "Server error"},
        503: {"model": ErrorResponse, "description": "Service unavailable (LLM provider error)"},
    },
)
async def extract_document(request: ExtractionRequest) -> ExtractionResponse:
    """
    Extract structured data from a document.

    Accepts document text and returns extracted invoice data with metadata.
    All extractions are tracked through the token tracker for cost accounting.
    """
    # Validate input
    if not request.text or not request.text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Document text cannot be empty",
        )

    orchestrator = get_orchestrator()

    # Write text to temporary file and extract
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, encoding="utf-8"
        ) as tmp:
            tmp.write(request.text)
            tmp_path = tmp.name

        result = orchestrator.extract(tmp_path)

        # Return successful response
        return ExtractionResponse(
            result=result.invoice.model_dump(),
            metadata={
                "session_id": result.session_id,
                "tokens_used": result.total_tokens,
                "attempts": result.attempts,
                "latency_ms": result.total_latency_ms,
            },
        )

    except ExtractionError as exc:
        # Extraction failed after retries
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        # Unexpected error
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unexpected error during extraction",
        ) from exc
    finally:
        # Clean up temp file
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except FileNotFoundError:
                pass
