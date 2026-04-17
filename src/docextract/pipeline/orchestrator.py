import json
import re
import uuid
from dataclasses import dataclass, field

from docextract.llm.base import LLMClient
from docextract.observability.logger import get_logger
from docextract.pipeline.validator import ValidationError, validate
from docextract.prompts.invoice_extraction import (
    EXTRACTION_SYSTEM_PROMPT,
    EXTRACTION_USER_PROMPT_TEMPLATE,
    RETRY_USER_PROMPT_TEMPLATE,
)
from docextract.schemas.invoice import Invoice
from docextract.tools.base import DocumentReader

log = get_logger(__name__)


class ExtractionError(Exception):
    """Raised when extraction fails after all retries are exhausted."""


@dataclass
class ExtractionResult:
    invoice: Invoice
    session_id: str
    attempts: int
    total_tokens: int
    total_latency_ms: float
    source: str


@dataclass
class Orchestrator:
    client: LLMClient
    readers: dict[str, DocumentReader] = field(default_factory=dict)
    max_retries: int = 2

    def extract(self, source: str) -> ExtractionResult:
        session_id = str(uuid.uuid4())
        log.info("extraction_start", session_id=session_id, source=source)

        # Read document
        ext = _get_extension(source)
        reader = self.readers.get(ext)
        if reader is None:
            raise ExtractionError(f"No reader registered for extension '{ext}' (source: {source})")

        doc = reader.read(source)
        log.info("document_read", session_id=session_id, source=source, char_count=doc.char_count)

        schema_description = json.dumps(Invoice.model_json_schema(), indent=2)
        total_tokens = 0
        total_latency_ms = 0.0

        # First extraction attempt
        caller = "extraction"
        user_prompt = EXTRACTION_USER_PROMPT_TEMPLATE.format(
            schema_description=schema_description,
            document_text=doc.text,
        )

        for attempt in range(1, self.max_retries + 2):
            log.info("llm_call", session_id=session_id, caller=caller, attempt=attempt)

            response = self.client.complete(
                EXTRACTION_SYSTEM_PROMPT,
                user_prompt,
                caller=caller,
                session_id=session_id,
            )
            total_tokens += response.total_tokens
            total_latency_ms += response.latency_ms

            raw_json = _extract_json(response.content)
            log.info(
                "llm_response", session_id=session_id, caller=caller, tokens=response.total_tokens
            )

            try:
                invoice = validate(raw_json, Invoice)
                log.info(
                    "validation_success",
                    session_id=session_id,
                    attempt=attempt,
                    total_tokens=total_tokens,
                )
                return ExtractionResult(
                    invoice=invoice,
                    session_id=session_id,
                    attempts=attempt,
                    total_tokens=total_tokens,
                    total_latency_ms=total_latency_ms,
                    source=source,
                )
            except ValidationError as exc:
                log.warning(
                    "validation_failure",
                    session_id=session_id,
                    attempt=attempt,
                    error=exc.message,
                )
                if attempt > self.max_retries:
                    log.error(
                        "extraction_failed",
                        session_id=session_id,
                        attempts=attempt,
                        error=exc.message,
                    )
                    raise ExtractionError(
                        f"Extraction failed after {attempt} attempt(s): {exc.message}"
                    ) from exc

                # Prepare retry prompt
                caller = f"retry_{attempt}"
                user_prompt = RETRY_USER_PROMPT_TEMPLATE.format(
                    validation_errors=exc.message,
                    document_text=doc.text,
                )
                log.warning("retry", session_id=session_id, retry_caller=caller)

        # Should never reach here, but satisfy type checker
        raise ExtractionError("Unexpected state: retry loop exhausted")  # pragma: no cover


def _get_extension(source: str) -> str:
    import os

    _, ext = os.path.splitext(source)
    return ext.lower()


def _extract_json(content: str) -> str:
    """Extract the first JSON object from LLM response content."""
    # Strip markdown code fences if present
    fenced = re.search(r"```(?:json)?\s*([\s\S]*?)```", content)
    if fenced:
        return fenced.group(1).strip()

    # Find first {...} block
    start = content.find("{")
    if start == -1:
        return content.strip()

    depth = 0
    for i, ch in enumerate(content[start:], start):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return content[start : i + 1]

    return content[start:].strip()
