"""Placeholder helpers for the automatic validation-repair pass.

The validator (workspace tools/ndiv_loc.py) requires the list of placeholders in a
translation to equal the list in the English source. Some placeholders only exist for
English grammar and are naturally dropped in other languages:

* ``%s`` used as an English plural suffix, glued directly after a word or another
  placeholder (``TANK%s``, ``%d%s``, ``sortie%s``). It is substituted with ``"s"`` or
  ``""`` by the game, so keeping it in Japanese would print a stray "s".
* brace pronoun / auxiliary slots such as ``{her}``, ``{them}``, ``{their}``, ``{theyre}``,
  ``{THEY}``, ``{HAS}`` or the plural marker ``{s}``: Japanese can rephrase the sentence
  without them.

Everything else (``%d``, ``%.1f``, ``{name}``, ``{who}``, ``{n}`` ...) carries data and
must never be dropped.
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
GRAMMAR_BRACE_PLACEHOLDERS = {
    "s", "es",
    "he", "she", "him", "her", "hers", "his", "it", "its",
    "they", "them", "their", "theirs", "theyre", "theyve", "theyd", "theyll",
    "has", "have", "is", "are", "was", "were", "do", "does", "did",
    "dont", "doesnt", "isnt", "arent", "wasnt", "werent",
    "himself", "herself", "themself", "themselves",
}


def placeholder_matches(text: str) -> list[tuple[str, int]]:
    """Every placeholder in `text` as (token, start offset)."""
    return [(m.group(0), m.start()) for m in PLACEHOLDER_RE.finditer(text)]


def is_grammar_only(token: str, src: str, start: int) -> bool:
    """Whether this source placeholder is English grammar that a translation may drop."""
    if token.startswith("{") and token.endswith("}"):
        return token[1:-1].lower() in GRAMMAR_BRACE_PLACEHOLDERS
    if token == "%s":
        # A plural suffix is glued to the preceding word or placeholder ("TANK%s", "%d%s").
        return start > 0 and src[start - 1].isalnum()
    return False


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
            if all(is_grammar_only(tok, src, start) for tok, start in rest):
                return tuple(tok for tok, _start in rest)
            return None
        if i == len(src_tokens):
            return None
        tok, start = src_tokens[i]
        if tok == tgt_tokens[j]:
            matched = solve(i + 1, j + 1)
            if matched is not None:
                return matched
        if is_grammar_only(tok, src, start):
            skipped = solve(i + 1, j)
            if skipped is not None:
                return (tok,) + skipped
        return None

    res = solve(0, 0)
    return list(res) if res else None
