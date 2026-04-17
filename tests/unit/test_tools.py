"""Unit tests for document readers."""

import pytest

from docextract.tools.markdown_reader import MarkdownReader
from docextract.tools.text_reader import DocumentReadError, TextReader


def test_text_reader_reads_txt_file(tmp_path):
    doc = tmp_path / "invoice.txt"
    doc.write_text("Hello invoice", encoding="utf-8")

    reader = TextReader()
    result = reader.read(str(doc))

    assert result.text == "Hello invoice"
    assert result.source == str(doc)
    assert result.char_count == 13
    assert result.format == "text"


def test_text_reader_supported_extensions():
    assert TextReader().supported_extensions() == [".txt"]


def test_text_reader_raises_on_missing_file():
    with pytest.raises(DocumentReadError, match="not found"):
        TextReader().read("/nonexistent/path/file.txt")


def test_markdown_reader_strips_headers(tmp_path):
    doc = tmp_path / "invoice.md"
    doc.write_text("# Title\n\n## Section\n\nParagraph text.", encoding="utf-8")

    result = MarkdownReader().read(str(doc))

    assert "# Title" not in result.text
    assert "## Section" not in result.text
    assert "Title" in result.text
    assert "Section" in result.text
    assert "Paragraph text." in result.text


def test_markdown_reader_strips_links(tmp_path):
    doc = tmp_path / "invoice.md"
    doc.write_text("[Click here](https://example.com) for details.", encoding="utf-8")

    result = MarkdownReader().read(str(doc))

    assert "Click here" in result.text
    assert "https://example.com" not in result.text


def test_markdown_reader_preserves_code_blocks(tmp_path):
    doc = tmp_path / "invoice.md"
    doc.write_text("Text\n\n```python\ncode here\n```\n\nMore text.", encoding="utf-8")

    result = MarkdownReader().read(str(doc))

    assert "```python" in result.text
    assert "code here" in result.text


def test_markdown_reader_supported_extensions():
    assert MarkdownReader().supported_extensions() == [".md"]


def test_markdown_reader_raises_on_missing_file():
    with pytest.raises(DocumentReadError, match="not found"):
        MarkdownReader().read("/nonexistent/path/file.md")


def test_markdown_reader_format_field(tmp_path):
    doc = tmp_path / "test.md"
    doc.write_text("content", encoding="utf-8")
    result = MarkdownReader().read(str(doc))
    assert result.format == "markdown"
