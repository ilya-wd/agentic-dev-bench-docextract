import os
import time

import openai

from docextract.llm.base import LLMClient, LLMResponse


class LLMProviderError(Exception):
    """Raised when an LLM provider call fails."""


class OpenAIProvider(LLMClient):
    """OpenAI-compatible LLM provider."""

    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        self._api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self._model = model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        self._client = openai.OpenAI(api_key=self._api_key)

    def complete(self, system_prompt: str, user_prompt: str, **kwargs: object) -> LLMResponse:
        start = time.monotonic()
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                **kwargs,  # type: ignore[arg-type]
            )
        except openai.OpenAIError as exc:
            raise LLMProviderError(f"OpenAI API error: {exc}") from exc

        latency_ms = (time.monotonic() - start) * 1000

        usage = response.usage
        if usage is None:
            raise LLMProviderError(
                "OpenAI response missing usage data — cannot track tokens")

        content = response.choices[0].message.content or ""

        return LLMResponse(
            content=content,
            model=response.model,
            input_tokens=usage.prompt_tokens,
            output_tokens=usage.completion_tokens,
            total_tokens=usage.total_tokens,
            latency_ms=latency_ms,
            provider=self.get_provider_name(),
        )

    def get_provider_name(self) -> str:
        return "openai"
