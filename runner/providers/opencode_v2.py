"""OpenCode v2 server API adapter (`opencode serve` -> POST /api/experimental/generate/text).

The v2 server owns all provider credentials; this client only needs the server URL,
its Basic-auth password (username is always "opencode") and a model reference.
"""
from __future__ import annotations

import base64
import time

import httpx

from .base import ProviderError, TranslationRequest, TranslationResponse, parse_translation_json


class OpenCodeV2Provider:
    name = "opencode_v2"

    def __init__(
        self,
        *,
        server_url: str,
        password: str = "",
        model: str,
        provider_id: str = "opencode",
        timeout: float = 600.0,
        max_attempts: int = 3,
        transport: httpx.BaseTransport | None = None,
        sleep=time.sleep,
    ):
        if not model:
            raise ValueError("a model is required (LLM_MODEL / LLM_MODEL_<LANG>), e.g. deepseek-v4.1-flash")
        self.server_url = (server_url or "").strip().rstrip("/")
        if not self.server_url:
            raise ValueError("an OpenCode server URL is required (OPENCODE_SERVER_URL, e.g. http://127.0.0.1:4096)")
        self.endpoint = f"{self.server_url}/api/experimental/generate/text"
        self.password = password or ""
        # Accept "providerID/modelID" (e.g. opencode-go/deepseek-v4.1-flash) or a bare model id.
        if "/" in model:
            self.provider_id, self.model_id = model.split("/", 1)
        else:
            self.provider_id, self.model_id = provider_id or "opencode", model
        self.model = f"{self.provider_id}/{self.model_id}"
        self.timeout = timeout
        self.max_attempts = max(1, max_attempts)
        self._sleep = sleep
        self._client = httpx.Client(timeout=timeout, transport=transport)

    def _headers(self) -> dict:
        headers = {"Content-Type": "application/json"}
        if self.password:
            token = base64.b64encode(f"opencode:{self.password}".encode("utf-8")).decode("ascii")
            headers["Authorization"] = f"Basic {token}"
        return headers

    def translate(self, request: TranslationRequest) -> TranslationResponse:
        payload = {
            # generate/text takes one prompt string: the translation brief, glossary and
            # placeholders travel together with the batch payload.
            "prompt": f"{request.system}\n\n{request.user}",
            "model": {"providerID": self.provider_id, "id": self.model_id},
        }

        last_error: ProviderError | None = None
        for attempt in range(self.max_attempts):
            try:
                resp = self._client.post(self.endpoint, headers=self._headers(), json=payload)
            except httpx.HTTPError as exc:
                last_error = ProviderError(f"request to {self.endpoint} failed: {exc}", retryable=True)
            else:
                if resp.status_code == 429 or resp.status_code >= 500:
                    last_error = ProviderError(
                        f"POST {self.endpoint} -> HTTP {resp.status_code}: {resp.text[:300]}", retryable=True)
                elif resp.status_code >= 400:
                    hint = " (check OPENCODE_SERVER_PASSWORD)" if resp.status_code == 401 else \
                        " (check LLM_MODEL / OPENCODE_PROVIDER_ID against GET /api/model)"
                    raise ProviderError(
                        f"POST {self.endpoint} -> HTTP {resp.status_code}: {resp.text[:500]}{hint}",
                        retryable=False)
                else:
                    try:
                        data = resp.json()
                        content = data["data"]["text"]
                    except (ValueError, KeyError, TypeError) as exc:
                        raise ProviderError(f"unexpected OpenCode v2 response shape: {exc}; {resp.text[:300]}")
                    translations = parse_translation_json(content, [e["i"] for e in request.entries])
                    # generate/text does not report token usage.
                    return TranslationResponse(translations=translations, model=self.model)
            if attempt < self.max_attempts - 1:
                self._sleep(min(2 ** attempt, 8))
        assert last_error is not None
        raise last_error

    def close(self) -> None:
        self._client.close()
