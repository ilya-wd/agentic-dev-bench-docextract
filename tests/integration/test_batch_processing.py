"""Tests for batch document processing."""

from pathlib import Path

from docextract.llm.token_tracker import TokenTracker
from docextract.pipeline.orchestrator import ExtractionError, Orchestrator
from docextract.tools.markdown_reader import MarkdownReader
from docextract.tools.text_reader import TextReader
from tests.conftest import DOCUMENTS_DIR, load_recorded_client

_READERS = {
    ".txt": TextReader(),
    ".md": MarkdownReader(),
}


def _make_batch_pipeline(
    fixture_names: list[str], temp_token_db: str, max_retries: int = 2
) -> tuple[list[Orchestrator], list[str]]:
    """Create one orchestrator per document (each with its own fixture)."""
    pipelines = []
    for name in fixture_names:
        recorded = load_recorded_client(name)
        tracker = TokenTracker(recorded, db_path=temp_token_db)
        pipelines.append(Orchestrator(client=tracker, readers=_READERS, max_retries=max_retries))
    return pipelines


def test_batch_processes_all_documents(tmp_path: Path) -> None:
    db = str(tmp_path / "tokens.db")
    fixtures = [
        "simple_invoice_extraction",
        "messy_invoice_extraction",
        "multi_item_invoice_extraction",
    ]
    doc_files = [
        DOCUMENTS_DIR / "simple_invoice.txt",
        DOCUMENTS_DIR / "messy_invoice.txt",
        DOCUMENTS_DIR / "multi_item_invoice.txt",
    ]
    pipelines = _make_batch_pipeline(fixtures, db)

    results = []
    for pipeline, doc in zip(pipelines, doc_files):
        result = pipeline.extract(str(doc))
        results.append(result)

    assert len(results) == 3
    assert all(r.invoice is not None for r in results)


def test_batch_continues_on_single_failure(tmp_path: Path) -> None:
    db = str(tmp_path / "tokens.db")

    # First pipeline will fail (exhausted), second will succeed
    failing = load_recorded_client("all_retries_exhausted")
    failing_tracker = TokenTracker(failing, db_path=db)
    failing_pipeline = Orchestrator(client=failing_tracker, readers=_READERS, max_retries=2)

    succeeding = load_recorded_client("simple_invoice_extraction")
    succeeding_tracker = TokenTracker(succeeding, db_path=db)
    succeeding_pipeline = Orchestrator(client=succeeding_tracker, readers=_READERS)

    succeeded = 0
    failed = 0

    for pipeline, doc in [
        (failing_pipeline, DOCUMENTS_DIR / "simple_invoice.txt"),
        (succeeding_pipeline, DOCUMENTS_DIR / "simple_invoice.txt"),
    ]:
        try:
            pipeline.extract(str(doc))
            succeeded += 1
        except ExtractionError:
            failed += 1

    assert succeeded == 1
    assert failed == 1


def test_batch_each_document_gets_own_session_id(tmp_path: Path) -> None:
    db = str(tmp_path / "tokens.db")
    fixtures = ["simple_invoice_extraction", "messy_invoice_extraction"]
    docs = [DOCUMENTS_DIR / "simple_invoice.txt", DOCUMENTS_DIR / "messy_invoice.txt"]
    pipelines = _make_batch_pipeline(fixtures, db)

    session_ids = []
    for pipeline, doc in zip(pipelines, docs):
        result = pipeline.extract(str(doc))
        session_ids.append(result.session_id)

    assert len(set(session_ids)) == 2, "Each document should have a unique session_id"


def test_batch_summary_counts(tmp_path: Path) -> None:
    db = str(tmp_path / "tokens.db")
    fixtures = [
        "simple_invoice_extraction",
        "messy_invoice_extraction",
        "all_retries_exhausted",
    ]
    docs = [
        DOCUMENTS_DIR / "simple_invoice.txt",
        DOCUMENTS_DIR / "messy_invoice.txt",
        DOCUMENTS_DIR / "simple_invoice.txt",
    ]
    pipelines = _make_batch_pipeline(fixtures, db)

    total = len(docs)
    succeeded = 0
    failed = 0

    for pipeline, doc in zip(pipelines, docs):
        try:
            pipeline.extract(str(doc))
            succeeded += 1
        except ExtractionError:
            failed += 1

    assert total == 3
    assert succeeded == 2
    assert failed == 1
