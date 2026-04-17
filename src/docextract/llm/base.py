from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class LLMResponse:
    content: str
    model: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    latency_ms: float
    provider: str


class LLMClient(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    def complete(self, system_prompt: str, user_prompt: str, **kwargs: object) -> LLMResponse:
        """Send a completion request and return a structured response."""
        ...

    @abstractmethod
    def get_provider_name(self) -> str:
        """Return the provider identifier string."""
        ...
