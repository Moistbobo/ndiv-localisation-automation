"""Placeholder classification shared by the validator (tools/ndiv_loc.py) and the runner.

A translation must keep the English source's placeholders in order.

Every ``%s``, ``%d`` ... is required, including an English plural suffix (``WIN%s``): the game
compares them and shows the English line when one is missing. Brace slots that only hold English
grammar (``{them}``, ``{their}``, ``{theyre}``, ``{THEY}``, ``{HAS}``, ``{s}``) may be dropped;
the game still shows the line, but its translation check reports it. A language with
``slot_words`` in its config translates what goes into those slots, so it may not drop them.
"""
from __future__ import annotations

import re
from functools import lru_cache

PLACEHOLDER_RE = re.compile(
    r"%(?:\d+\$)?[-+#0]*\d*(?:\.\d+)?[sdifuxXc%]"
    r"|\{[A-Za-z_][A-Za-z0-9_]*\}"
    r"|\[[A-Za-z_][A-Za-z0-9_]*\]"
    r"|</?[A-Za-z][^>]*>"
)

# Brace placeholders that are English grammar only (compared case-insensitively).
GRAMMAR_BRACE_PLACEHOLDERS = {"s", "they", "them", "their", "theyre", "has"}


def placeholder_matches(text: str) -> list[tuple[str, int]]:
    """Every placeholder in `text` as (token, start offset)."""
    return [(m.group(0), m.start()) for m in PLACEHOLDER_RE.finditer(text)]


def is_grammar_only(token: str) -> bool:
    """Whether this source placeholder is English grammar that a translation may drop."""
    return token.startswith("{") and token[1:-1].lower() in GRAMMAR_BRACE_PLACEHOLDERS


def dropped_grammar_placeholders(src: str, tgt: str) -> list[str] | None:
    """Return the dropped grammar-only placeholders if `tgt` differs from `src` only by dropping them.

    `None` means the mismatch is not safe to waive: a meaningful placeholder is missing,
    a placeholder was reordered or duplicated, or the translation added one.
    """
    src_tokens = placeholder_matches(src)
    tgt_tokens = [token for token, _start in placeholder_matches(tgt)]

    @lru_cache(maxsize=None)
    def solve(i: int, j: int) -> tuple[str, ...] | None:
        """Match tgt_tokens[j:] against src_tokens[i:], dropping only grammar tokens."""
        if j == len(tgt_tokens):
            rest = src_tokens[i:]
            if all(is_grammar_only(tok) for tok, _start in rest):
                return tuple(tok for tok, _start in rest)
            return None
        if i == len(src_tokens):
            return None
        tok, _start = src_tokens[i]
        if tok == tgt_tokens[j]:
            matched = solve(i + 1, j + 1)
            if matched is not None:
                return matched
        if is_grammar_only(tok):
            skipped = solve(i + 1, j)
            if skipped is not None:
                return (tok,) + skipped
        return None

    res = solve(0, 0)
    return list(res) if res else None
