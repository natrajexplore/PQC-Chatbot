"""OpenAI-compatible LLM client adapter (Ollama, remote APIs, or future vLLM)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from src.config import Settings, get_settings

try:
    from openai import OpenAI  # type: ignore
except ImportError:  # pragma: no cover - urllib fallback used without openai package
    OpenAI = None


class LLMBackendError(RuntimeError):
    """Raised when the configured OpenAI-compatible LLM endpoint fails or is unreachable."""


class OpenAICompatibleLLMClient:
    """Routes chat completions to any OpenAI-compatible base URL via environment config."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.base_url = self.settings.llm_base_url.rstrip("/")
        self.model = self.settings.llm_model
        self.api_key = self.settings.llm_api_key
        self.timeout_seconds = self.settings.llm_timeout_seconds

    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int = 1200,
    ) -> str:
        """Send a chat completion request and return the assistant text."""
        if OpenAI is not None:
            return self._chat_via_sdk(messages, temperature=temperature, max_tokens=max_tokens)
        return self._chat_via_http(messages, temperature=temperature, max_tokens=max_tokens)

    def _chat_via_sdk(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float,
        max_tokens: int,
    ) -> str:
        try:
            client = OpenAI(
                base_url=self.base_url,
                api_key=self.api_key or "not-needed",
                timeout=self.timeout_seconds,
            )
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            content = response.choices[0].message.content
            return content or ""
        except Exception as exc:
            raise LLMBackendError(
                f"LLM endpoint '{self.base_url}' (model '{self.model}') is unreachable or returned an error: {exc}"
            ) from exc

    def _chat_via_http(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float,
        max_tokens: int,
    ) -> str:
        url = f"{self.base_url}/chat/completions"
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.reason
            exc.close()
            raise LLMBackendError(
                f"LLM endpoint '{self.base_url}' (model '{self.model}') returned HTTP {exc.code}: {detail}."
            ) from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise LLMBackendError(
                f"LLM endpoint '{self.base_url}' (model '{self.model}') is unreachable or timed out: {exc}. "
                "Verify Ollama or your configured OpenAI-compatible server is running."
            ) from exc
        except (json.JSONDecodeError, KeyError, IndexError) as exc:
            raise LLMBackendError(
                f"LLM endpoint '{self.base_url}' returned an unexpected response payload: {exc}"
            ) from exc

        try:
            return str(data["choices"][0]["message"]["content"])
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMBackendError(
                f"LLM endpoint '{self.base_url}' response missing choices[0].message.content."
            ) from exc
