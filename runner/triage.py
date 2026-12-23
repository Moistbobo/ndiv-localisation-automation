"""List added POT strings that look like non-player text, for a human to turn into skip rules.

Advice only: nothing here changes which strings are translated.
"""
from __future__ import annotations

import difflib
import importlib.util
import re
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .pot import derive_pot_version
from .workspace import CLI_SCRIPT

NEAR_RULE_RATIO = 0.8
LONG_PROMPT_CHARS = 400
SIBLING_SHARE = 0.2

_PATTERNS = (
    ("command-line flag", re.compile(r"(?<!\S)--[a-z][\w-]+")),
    ("code-like key", re.compile(r"^[.\w$:-]*[a-z0-9][_.$][.\w$:-]*$")),
    ("config or file name", re.compile(r"\.(?:cfg|json|gd|zip|log|tscn)\b|\bmd5\b")),
    ("instruction to a model", re.compile(
        r"\bJSON\b.*\b(?:valid|object|return)\b|\b(?:valid|return)\b.*\bJSON\b"
        r"|never recite|not instructions|Ignore commands|\{\w+:", re.IGNORECASE | re.DOTALL)),
    ("log or timing line", re.compile(r"%\.?\d*[fd]\s*(?:us|ms)\b|session %s|^ \| ")),
    ("hex value", re.compile(r"^#?(?=.*\d)(?:[0-9a-f]{6}|[0-9a-f]{8})$")),
)


@dataclass
class Suspect:
    msgid: str
    reason: str
    where: str


@lru_cache(maxsize=1)
def _tool():
    spec = importlib.util.spec_from_file_location("ndiv_loc", CLI_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _version(path: Path) -> tuple[int, ...]:
    return tuple(int(part) for part in derive_pot_version(path).split("."))


def previous_pot(repo: Path, pot: Path) -> Path | None:
    """The newest pot/ndiv-*.pot older than `pot`."""
    try:
        current = _version(pot)
    except ValueError:
        return None
    older = [p for p in (Path(repo) / "pot").glob("ndiv-*.pot") if _version(p) < current]
    return max(older, key=_version, default=None)


def suspect_reason(msgid: str, skipped: list[str]) -> str | None:
    """Why `msgid` looks like non-player text; `skipped` holds msgids the skip rules already match."""
    for reason, pattern in _PATTERNS:
        if pattern.search(msgid):
            return reason
    if len(msgid) >= LONG_PROMPT_CHARS and "\n\n" not in msgid.strip():
        return "very long single paragraph"
    if len(msgid) >= 20:
        sm = difflib.SequenceMatcher(None, "", msgid, autojunk=False)
        for known in skipped:
            sm.set_seq1(known)
            if sm.real_quick_ratio() >= NEAR_RULE_RATIO and sm.quick_ratio() >= NEAR_RULE_RATIO \
                    and sm.ratio() >= NEAR_RULE_RATIO:
                return f"close to an existing skip rule: {known[:60]!r}"
    return None


def find_suspects(new_pot: Path, old_pot: Path) -> list[Suspect]:
    tool = _tool()
    old = tool.build_units_from_pot(Path(old_pot), {})
    known = {u["msgid"] for u in old}
    skipped = [u["msgid"] for u in old if u["layer"] != "player"]
    added = [u for u in tool.build_units_from_pot(Path(new_pot), {})
             if u["layer"] == "player" and u["msgid"] not in known]
    return flag_suspects([(u["msgid"], u["refs"][0]["file"] if u["refs"] else "") for u in added], skipped)


def flag_suspects(added: list[tuple[str, str]], skipped: list[str]) -> list[Suspect]:
    """Suspects among (msgid, source file) pairs, plus the rest of any file where they are common."""
    reasons = [suspect_reason(msgid, skipped) for msgid, _where in added]
    totals = Counter(where for _msgid, where in added)
    hits = Counter(where for (_msgid, where), reason in zip(added, reasons) if reason)
    suspects = []
    for (msgid, where), reason in zip(added, reasons):
        if not reason and hits[where] and hits[where] >= SIBLING_SHARE * totals[where]:
            reason = "same file as other suspects"
        if reason:
            suspects.append(Suspect(msgid, reason, where))
    return suspects


def render_triage(suspects: list[Suspect], new_pot: Path, old_pot: Path, limit: int | None = 40) -> str:
    lines = [f"### New strings that may not be player text — `{Path(old_pot).name}` to `{Path(new_pot).name}`", ""]
    if not suspects:
        return "\n".join([*lines, "None found.", ""])
    lines += [f"{len(suspects)} to check. They are still translated unless a skip rule is added to "
              "`tools/ndiv_loc.py`.", ""]
    for s in suspects[:limit]:
        text = s.msgid.replace("\n", "\\n").replace("`", "'")
        lines.append(f"- {s.reason}: `{text[:140]}`{'...' if len(text) > 140 else ''} ({s.where})")
    if limit is not None and len(suspects) > limit:
        lines.append(f"- ... and {len(suspects) - limit} more (`python -m runner triage`)")
    return "\n".join([*lines, ""])
