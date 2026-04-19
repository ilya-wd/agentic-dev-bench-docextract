"""Server configuration."""

from dataclasses import dataclass


@dataclass
class ServerConfig:
    """Configuration for the web server."""

    host: str = "127.0.0.1"
    port: int = 8000

    @property
    def bind_address(self) -> str:
        """Return the full bind address."""
        return f"{self.host}:{self.port}"
