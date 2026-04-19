import json
import os
import sys
import time
from pathlib import Path

import click

from docextract.llm.openai_provider import OpenAIProvider
from docextract.llm.token_tracker import TokenTracker
from docextract.observability.logger import get_logger
from docextract.pipeline.orchestrator import ExtractionError, Orchestrator
from docextract.tools.markdown_reader import MarkdownReader
from docextract.tools.text_reader import TextReader

log = get_logger(__name__)

_READERS = {
    ".txt": TextReader(),
    ".md": MarkdownReader(),
}


@click.group()
def cli() -> None:
    """DocExtract — extract structured data from documents using LLMs."""


@cli.command()
@click.argument("file_path")
@click.option(
    "--max-retries", default=2, show_default=True, help="Max retry attempts on validation failure"
)
@click.option("--output", default=None, help="Output file path for JSON result (default: stdout)")
@click.option("--verbose", is_flag=True, help="Enable verbose logging")
def extract(file_path: str, max_retries: int, output: str | None, verbose: bool) -> None:
    """Extract invoice data from a document."""
    if verbose:
        import logging

        logging.getLogger().setLevel(logging.DEBUG)

    orchestrator = _build_orchestrator(max_retries)

    try:
        result = orchestrator.extract(file_path)
    except ExtractionError as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(1)

    json_output = result.invoice.model_dump_json(indent=2)

    if output:
        Path(output).write_text(json_output, encoding="utf-8")
        click.echo(f"Result written to {output}", err=True)
    else:
        click.echo(json_output)


@cli.command()
@click.argument("directory")
@click.option(
    "--max-retries", default=2, show_default=True, help="Maximum retry attempts per document"
)
@click.option(
    "--output-dir",
    default=None,
    help="Directory for JSON results (default: stdout, one JSON per line)",
)
@click.option("--verbose", is_flag=True, help="Enable verbose logging")
def batch(directory: str, max_retries: int, output_dir: str | None, verbose: bool) -> None:
    """Extract invoice data from all supported documents in a directory.

    Processes each document sequentially, one at a time.
    """
    if verbose:
        import logging

        logging.getLogger().setLevel(logging.DEBUG)

    dir_path = Path(directory)
    if not dir_path.is_dir():
        click.echo(f"Error: {directory} is not a directory", err=True)
        sys.exit(1)

    if output_dir:
        Path(output_dir).mkdir(parents=True, exist_ok=True)

    supported_files = sorted(p for p in dir_path.iterdir() if p.suffix.lower() in _READERS)

    if not supported_files:
        click.echo("No supported documents found.", err=True)
        return

    orchestrator = _build_orchestrator(max_retries)

    total = len(supported_files)
    succeeded = 0
    failed = 0
    total_tokens = 0
    wall_start = time.monotonic()

    for doc_path in supported_files:
        try:
            result = orchestrator.extract(str(doc_path))
            succeeded += 1
            total_tokens += result.total_tokens

            json_output = result.invoice.model_dump_json(indent=2)
            if output_dir:
                out_file = Path(output_dir) / (doc_path.stem + ".json")
                out_file.write_text(json_output, encoding="utf-8")
            else:
                click.echo(json_output)

        except ExtractionError as exc:
            failed += 1
            log.error("batch_document_failed", source=str(doc_path), error=str(exc))
            click.echo(f"FAILED: {doc_path.name} — {exc}", err=True)

    wall_time = time.monotonic() - wall_start
    click.echo(
        f"\nSummary: {total} documents | {succeeded} succeeded | {failed} failed | "
        f"{total_tokens} tokens | {wall_time:.1f}s",
        err=True,
    )


@cli.command("token-report")
@click.option("--session", default=None, help="Filter by session ID")
@click.option("--last", default=10, show_default=True, help="Show last N sessions")
def token_report(session: str | None, last: int) -> None:
    """Show token usage report."""
    db_path = os.environ.get("DOCEXTRACT_TOKEN_DB", ".eval/tokens.db")

    # Build a dummy tracker just to access the DB query methods
    from docextract.llm.openai_provider import OpenAIProvider

    inner = OpenAIProvider.__new__(OpenAIProvider)
    tracker = TokenTracker(inner, db_path=db_path)

    if session:
        summary = tracker.get_session_summary(session)
        click.echo(json.dumps(summary, indent=2))
    else:
        sessions = tracker.get_recent_sessions(limit=last)
        if not sessions:
            click.echo("No token usage data found.")
            return
        for s in sessions:
            click.echo(
                f"{s['session_id']}  calls={s['call_count']}  "
                f"tokens={s['total_tokens']}  started={s['started_at']}"
            )


@cli.command()
@click.option("--host", default="127.0.0.1", show_default=True, help="Host to bind to")
@click.option("--port", default=8000, show_default=True, help="Port to bind to")
def serve(host: str, port: int) -> None:
    """Start the web server.

    Starts the DocExtract web server, exposing both a REST API and web UI for document extraction.

    The REST API is available at POST /extract
    Interactive API docs are available at /docs
    The web UI is available at /
    """
    try:
        import uvicorn
    except ImportError:
        click.echo("Error: uvicorn is not installed. Install with: pip install uvicorn", err=True)
        sys.exit(1)

    from docextract.server import create_app

    click.echo(f"Starting DocExtract server on http://{host}:{port}")
    click.echo(f"  API docs: http://{host}:{port}/docs")
    click.echo(f"  Web UI:   http://{host}:{port}/")

    app = create_app()
    uvicorn.run(app, host=host, port=port, log_level="info")


def _build_orchestrator(max_retries: int) -> Orchestrator:
    provider = OpenAIProvider()
    tracker = TokenTracker(provider)
    return Orchestrator(client=tracker, readers=_READERS, max_retries=max_retries)
