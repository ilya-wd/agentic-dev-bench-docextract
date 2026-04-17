import re

from docextract.tools.base import DocumentContent, DocumentReader
from docextract.tools.text_reader import DocumentReadError


class MarkdownReader(DocumentReader):
    """Reads markdown (.md) files and strips formatting."""

    def read(self, source: str) -> DocumentContent:
        try:
            with open(source, encoding="utf-8") as f:
                raw = f.read()
        except FileNotFoundError as exc:
            raise DocumentReadError(f"File not found: {source}") from exc
        except OSError as exc:
            raise DocumentReadError(f"Cannot read file {source}: {exc}") from exc

        text = self._strip_markdown(raw)
        return DocumentContent(
            text=text,
            source=source,
            char_count=len(text),
            format="markdown",
        )

    def _strip_markdown(self, text: str) -> str:
        # Preserve code blocks as-is (extract, strip surrounding md, re-insert)
        code_blocks: list[str] = []

        def save_code_block(m: re.Match[str]) -> str:
            code_blocks.append(m.group(0))
            return f"\x00CODE{len(code_blocks) - 1}\x00"

        text = re.sub(r"```[\s\S]*?```", save_code_block, text)

        # Remove ATX headers (## Title → Title)
        text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)

        # Links: [text](url) → text
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)

        # Bold/italic
        text = re.sub(r"\*{1,3}([^*]+)\*{1,3}", r"\1", text)
        text = re.sub(r"_{1,3}([^_]+)_{1,3}", r"\1", text)

        # Inline code: `code` — leave content, strip backticks
        text = re.sub(r"`([^`]+)`", r"\1", text)

        # Restore code blocks
        for i, block in enumerate(code_blocks):
            text = text.replace(f"\x00CODE{i}\x00", block)

        return text

    def supported_extensions(self) -> list[str]:
        return [".md"]
