"""Unit tests for the validator module — no LLM calls."""

import pytest

from docextract.pipeline.validator import ValidationError, validate
from docextract.schemas.invoice import Invoice

_VALID_JSON = """{
  "vendor_name": "Acme Corp",
  "invoice_number": "INV-001",
  "invoice_date": "2024-01-15",
  "due_date": null,
  "line_items": [{"description": "Widget", "quantity": 1.0, "unit_price": 10.0, "total": 10.0}],
  "subtotal": 10.0,
  "tax_amount": null,
  "total_amount": 10.0,
  "currency": "USD",
  "notes": null
}"""


def test_valid_json_passes() -> None:
    invoice = validate(_VALID_JSON, Invoice)
    assert invoice.vendor_name == "Acme Corp"
    assert invoice.invoice_number == "INV-001"
    assert len(invoice.line_items) == 1


def test_invalid_json_returns_error() -> None:
    with pytest.raises(ValidationError) as exc_info:
        validate("{not valid json", Invoice)
    assert "Invalid JSON" in exc_info.value.message


def test_missing_required_field_returns_error() -> None:
    json_missing_vendor = """{
      "invoice_number": "INV-001",
      "invoice_date": "2024-01-15",
      "line_items": [{"description": "Widget", "quantity": 1.0, "unit_price": 10.0, "total": 10.0}],
      "subtotal": 10.0,
      "total_amount": 10.0
    }"""
    with pytest.raises(ValidationError) as exc_info:
        validate(json_missing_vendor, Invoice)
    assert "vendor_name" in exc_info.value.message


def test_wrong_type_returns_error() -> None:
    json_bad_type = """{
      "vendor_name": "Acme Corp",
      "invoice_number": "INV-001",
      "invoice_date": "not-a-date",
      "line_items": [{"description": "Widget", "quantity": 1.0, "unit_price": 10.0, "total": 10.0}],
      "subtotal": 10.0,
      "total_amount": 10.0
    }"""
    with pytest.raises(ValidationError) as exc_info:
        validate(json_bad_type, Invoice)
    assert "invoice_date" in exc_info.value.message
