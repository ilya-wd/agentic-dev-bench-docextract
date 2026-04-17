from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class DocumentContent:
    text: str
    source: str
    char_count: int
    format: str  # "text" or "markdown"


class DocumentReader(ABC):
    """Abstract base class for document readers."""

    @abstractmethod
    def read(self, source: str) -> DocumentContent:
        """Read a document and return its content."""
        ...

    @abstractmethod
    def supported_extensions(self) -> list[str]:
        """Return list of file extensions this reader handles."""
        ...
