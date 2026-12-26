"""Deterministic offline provider for tests and dry runs (no API calls)."""
from __future__ import annotations

import re

from .base import ProviderError, TranslationRequest, TranslationResponse

PLACEHOLDER_RE = re.compile(
    r"%(?:\d+\$)?[-+#0]*\d*(?:\.\d+)?[sdifuxXc%]"
    r"|\{[A-Za-z_][A-Za-z0-9_]*\}"
    r"|\[[A-Za-z_][A-Za-z0-9_]*\]"
    r"|</?[A-Za-z][^>]*>"
)
_LEADING_FACE_RE = re.compile(r"^(\[[A-Za-z_]+\]\s*)")


def fake_translate(source: str, question_mark: str = "？") -> str:
    """Wrap the source in a CJK marker so validators see target-script text.

    Preserves leading/trailing whitespace, newline count, leading face tags and
    placeholder order, and replaces ASCII '?' with the language's question mark.
    """
    lead_len = len(source) - len(source.lstrip())
    trail_len = len(source) - len(source.rstrip())
    if lead_len + trail_len >= len(source):
        return source
    lead, body, trail = source[:lead_len], source[lead_len:len(source) - trail_len], source[len(source) - trail_len:]
    face = ""
    m = _LEADING_FACE_RE.match(body)
    if m:
        face, body = m.group(1), body[len(m.group(1)):]
    body = body.replace("?", question_mark)
    return f"{lead}{face}【译文】{body}{trail}"


def _apply_fault(text: str, fault: str) -> str:
    if fault == "drop_placeholder":
        m = PLACEHOLDER_RE.search(text)
        if m:
            return text[:m.start()] + text[m.end():]
        return text[:-1] if text else text
    if fault == "wrong_newline":
        return text.replace("\n", " ", 1)
    if fault == "ascii_question":
        return text.replace("？", "?")
    if fault == "empty":
        return ""
    raise ValueError(f"unknown fake fault: {fault!r}")


class FakeProvider:
    """Returns marker translations; `faults` injects a one-time error per index."""

    name = "fake"

    def __init__(self, question_mark: str = "？", faults: dict[int, str] | None = None,
                 always_faults: dict[int, str] | None = None, model: str = "fake-model",
                 garbage_on_first: bool = False):
        self.model = model
        self.question_mark = question_mark
        self.faults = dict(faults or {})
        self.always_faults = dict(always_faults or {})
        self.garbage_on_first = garbage_on_first
        self._faulted: set[int] = set()
        self._calls = 0
        self.calls: list[list[int]] = []

    def translate(self, request: TranslationRequest) -> TranslationResponse:
        self._calls += 1
        self.calls.append([e["i"] for e in request.entries])
        if self.garbage_on_first and self._calls == 1:
            raise ProviderError("model reply is not valid JSON (fake)", retryable=False)
        out: dict[int, str | list[str]] = {}
        for entry in request.entries:
            idx = entry["i"]
            if entry.get("msgid_plural"):
                n = int(entry.get("plural_forms") or 2)
                sources = [entry["msgid"]] + [entry["msgid_plural"]] * max(0, n - 1)
                value: str | list[str] = [fake_translate(s, self.question_mark) for s in sources[:n]]
            else:
                value = fake_translate(entry["msgid"], self.question_mark)
            fault = self.faults.get(idx)
            if fault and idx not in self._faulted:
                self._faulted.add(idx)
                value = self._fault_value(value, fault)
            if idx in self.always_faults:
                value = self._fault_value(value, self.always_faults[idx])
            out[idx] = value
        return TranslationResponse(translations=out, input_tokens=100, output_tokens=50, model=self.model)

    @staticmethod
    def _fault_value(value: str | list[str], fault: str) -> str | list[str]:
        if isinstance(value, list):
            return [_apply_fault(x, fault) for x in value]
        return _apply_fault(value, fault)
