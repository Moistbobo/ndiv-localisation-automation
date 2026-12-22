"""OpenAI-compatible /chat/completions adapter (OpenRouter, OpenAI, OpenCode Go, vLLM...)."""
from __future__ import annotations

import time

import httpx

from .base import ProviderError, TranslationRequest, TranslationResponse, parse_translation_json


class OpenAICompatProvider:
    name = "openai_compat"

    def __init__(
        self,
        *,
        base_url: str,
        api_key: str,
        model: str,
        timeout: float = 600.0,
        max_attempts: int = 3,
        temperature: float | None = None,
        json_mode: bool = True,
        transport: httpx.BaseTransport | None = None,
        sleep=time.sleep,
    ):
        if not model:
            raise ValueError("a model name is required (LLM_MODEL / LLM_MODEL_<LANG>)")
        if not api_key:
            raise ValueError("an API key is required (LLM_API_KEY)")
        self.base_url = base_url.strip().rstrip("/")
        # Accept either the base URL (https://host/v1) or the full chat-completions URL.
        if self.base_url.endswith("/chat/completions"):
            self.endpoint = self.base_url
        else:
            self.endpoint = f"{self.base_url}/chat/completions"
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.max_attempts = max(1, max_attempts)
        self.temperature = temperature
        self.json_mode = json_mode
        self._sleep = sleep
        self._client = httpx.Client(timeout=timeout, transport=transport)

    def _post(self, payload: dict) -> httpx.Response:
        return self._client.post(
            self.endpoint,
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            json=payload,
        )

    def translate(self, request: TranslationRequest) -> TranslationResponse:
        payload: dict = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": request.system},
                {"role": "user", "content": request.user},
            ],
        }
        if self.temperature is not None:
            payload["temperature"] = self.temperature
        if self.json_mode:
            payload["response_format"] = {"type": "json_object"}

        last_error: ProviderError | None = None
        for attempt in range(self.max_attempts):
            try:
                resp = self._post(payload)
            except httpx.HTTPError as exc:
                last_error = ProviderError(f"request to {self.endpoint} failed: {exc}", retryable=True)
            else:
                if resp.status_code == 429 or resp.status_code >= 500:
                    last_error = ProviderError(
                        f"POST {self.endpoint} -> HTTP {resp.status_code}: {resp.text[:300]}", retryable=True)
                elif resp.status_code >= 400:
                    raise ProviderError(
                        f"POST {self.endpoint} -> HTTP {resp.status_code}: {resp.text[:500]} "
                        f"(check LLM_BASE_URL and LLM_MODEL)", retryable=False)
                else:
                    try:
                        data = resp.json()
                        content = data["choices"][0]["message"]["content"]
                    except (ValueError, KeyError, IndexError, TypeError) as exc:
                        raise ProviderError(f"unexpected provider response shape: {exc}; {resp.text[:300]}")
                    usage = data.get("usage") or {}
                    translations = parse_translation_json(content, [e["i"] for e in request.entries])
                    return TranslationResponse(
                        translations=translations,
                        input_tokens=int(usage.get("prompt_tokens") or 0),
                        output_tokens=int(usage.get("completion_tokens") or 0),
                        cached_tokens=int((usage.get("prompt_tokens_details") or {}).get("cached_tokens")
                                          or usage.get("prompt_cache_hit_tokens") or 0),
                        reasoning_tokens=int((usage.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0),
                        model=str(data.get("model") or self.model),
                    )
            if attempt < self.max_attempts - 1:
                self._sleep(min(2 ** attempt, 8))
        assert last_error is not None
        raise last_error

    def close(self) -> None:
        self._client.close()
