from docextract.tools.base import DocumentContent, DocumentReader


class DocumentReadError(Exception):
    """Raised when a document cannot be read."""


class TextReader(DocumentReader):
    """Reads plain text (.txt) files."""

    def read(self, source: str) -> DocumentContent:
        try:
            with open(source, encoding="utf-8") as f:
                text = f.read()
        except FileNotFoundError as exc:
            raise DocumentReadError(f"File not found: {source}") from exc
        except OSError as exc:
            raise DocumentReadError(f"Cannot read file {source}: {exc}") from exc

        return DocumentContent(
            text=text,
            source=source,
            char_count=len(text),
            format="text",
        )

    def supported_extensions(self) -> list[str]:
        return [".txt"]
