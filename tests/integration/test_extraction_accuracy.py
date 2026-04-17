"""Schema compliance and numerical accuracy tests."""

from docextract.pipeline.orchestrator import Orchestrator
from tests.conftest import DOCUMENTS_DIR

_TOLERANCE = 0.02  # Allow 2 cent rounding difference


def test_all_required_fields_present(simple_pipeline: Orchestrator) -> None:
    result = simple_pipeline.extract(str(DOCUMENTS_DIR / "simple_invoice.txt"))
    inv = result.invoice

    assert inv.vendor_name
    assert inv.invoice_number
    assert inv.invoice_date is not None
    assert inv.line_items
    assert inv.subtotal >= 0
    assert inv.total_amount >= 0
    assert inv.currency


def test_line_items_have_consistent_totals(simple_pipeline: Orchestrator) -> None:
    result = simple_pipeline.extract(str(DOCUMENTS_DIR / "simple_invoice.txt"))

    for item in result.invoice.line_items:
        expected = item.quantity * item.unit_price
        assert abs(item.total - expected) <= _TOLERANCE, (
            f"Line item '{item.description}': total {item.total} != qty*price {expected}"
        )


def test_subtotal_matches_line_items(simple_pipeline: Orchestrator) -> None:
    result = simple_pipeline.extract(str(DOCUMENTS_DIR / "simple_invoice.txt"))
    inv = result.invoice

    expected_subtotal = sum(item.total for item in inv.line_items)
    assert abs(inv.subtotal - expected_subtotal) <= _TOLERANCE


def test_total_matches_subtotal_plus_tax(simple_pipeline: Orchestrator) -> None:
    result = simple_pipeline.extract(str(DOCUMENTS_DIR / "simple_invoice.txt"))
    inv = result.invoice

    tax = inv.tax_amount or 0.0
    expected_total = inv.subtotal + tax
    assert abs(inv.total_amount - expected_total) <= _TOLERANCE


def test_date_parsing_various_formats(
    simple_pipeline: Orchestrator, messy_pipeline: Orchestrator
) -> None:
    from datetime import date

    simple_result = simple_pipeline.extract(str(DOCUMENTS_DIR / "simple_invoice.txt"))
    assert simple_result.invoice.invoice_date == date(2024, 1, 15)

    messy_result = messy_pipeline.extract(str(DOCUMENTS_DIR / "messy_invoice.txt"))
    assert messy_result.invoice.invoice_date == date(2024, 1, 3)
