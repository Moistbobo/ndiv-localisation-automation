"""Provider contract shared by the OpenAI-compatible and fake providers."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Protocol


class ProviderError(RuntimeError):
    def __init__(self, message: str, *, retryable: bool = True):
        super().__init__(message)
        self.retryable = retryable


@dataclass
class TranslationRequest:
    system: str
    user: str
    entries: list[dict]


@dataclass
class TranslationResponse:
    translations: dict[int, str | list[str]] = field(default_factory=dict)
    input_tokens: int = 0
    output_tokens: int = 0
    cached_tokens: int = 0       # part of input_tokens
    reasoning_tokens: int = 0    # part of output_tokens
    model: str = ""


class Provider(Protocol):
    name: str
    model: str

    def translate(self, request: TranslationRequest) -> TranslationResponse: ...


_FENCE_RE = re.compile(r"^```(?:json)?\s*(.*?)\s*```$", re.DOTALL)


def parse_translation_json(text: str, expected_ids: list[int]) -> dict[int, str | list[str]]:
    """Parse the model's JSON reply into {index: translation}.

    A translation is a string for a normal entry or a list of strings for a plural
    entry. Missing ids are not an error here: the chunk loop asks for them again.
    Bad JSON, a missing "translations" object or other values are ProviderError.
    """
    if not isinstance(text, str) or not text.strip():
        raise ProviderError("empty model response")
    body = text.strip()
    m = _FENCE_RE.match(body)
    if m:
        body = m.group(1)
    try:
        data = json.loads(body)
    except json.JSONDecodeError as exc:
        # Some endpoints (notably one-shot text generation) wrap the JSON in prose despite
        # being asked not to. Accept the first complete JSON object in the reply.
        start = body.find("{")
        data = None
        if start >= 0:
            try:
                data, _end = json.JSONDecoder().raw_decode(body, start)
            except json.JSONDecodeError:
                data = None
        if data is None:
            raise ProviderError(f"model reply is not valid JSON: {exc}; got {body[:200]!r}") from exc
    if not isinstance(data, dict):
        raise ProviderError(f"model reply must be a JSON object, got {type(data).__name__}")
    table = data.get("translations")
    if not isinstance(table, dict):
        raise ProviderError(f"model reply has no 'translations' object: {body[:200]!r}")
    expected = set(expected_ids)
    out: dict[int, str | list[str]] = {}
    for key, value in table.items():
        try:
            idx = int(key)
        except (TypeError, ValueError):
            continue
        if idx not in expected:
            continue
        if isinstance(value, str):
            out[idx] = value
        elif isinstance(value, list) and value and all(isinstance(x, str) for x in value):
            out[idx] = value
        else:
            raise ProviderError(f"translation for [{idx}] is not a string or a list of strings")
    return out
