"""Plural-form helpers shared by the workspace CLI and the translation runner.

The kit POT uses gettext msgid_plural/msgid entries; a translation stores one string per
plural form in the target language. Workspaces may override the defaults with
``work/config.json`` -> ``"plural_forms": {"nplurals": N, "plural": "..."}``.
"""
from __future__ import annotations

DEFAULT_GENERIC = (2, "(n != 1)")

# Standard gettext Plural-Forms expressions per language code.
DEFAULT_PLURAL_FORMS: dict[str, tuple[int, str]] = {
    "ja": (1, "0"),
    "zh_TW": (1, "0"),
    "zh_CN": (1, "0"),
    "fr": (2, "(n > 1)"),
    "fr_CA": (2, "(n > 1)"),
    "es": (2, "(n != 1)"),
    "de": (2, "(n != 1)"),
    "pt_BR": (2, "(n > 1)"),
    "pt": (2, "(n > 1)"),
    "pl": (3, "(n==1 ? 0 : n%10>=2 && n%10<=4 && (n%100<10 || n%100>=20) ? 1 : 2)"),
    "ru": (3, "(n%10==1 && n%100!=11 ? 0 : n%10>=2 && n%10<=4 && (n%100<10 || n%100>=20) ? 1 : 2)"),
    "uk": (3, "(n%10==1 && n%100!=11 ? 0 : n%10>=2 && n%10<=4 && (n%100<12 || n%100>=14) ? 1 : 2)"),
    "la": (2, "(n != 1)"),
    "el": (2, "(n != 1)"),
    "vi": (1, "0"),
    "id": (1, "0"),
    "ko": (1, "0"),
}


def plural_forms(cfg: dict | None) -> tuple[int, str]:
    """(nplurals, plural expression) for a workspace config."""
    pf = (cfg or {}).get("plural_forms")
    if isinstance(pf, dict) and pf.get("nplurals"):
        return int(pf["nplurals"]), str(pf.get("plural", "0"))
    lang = (cfg or {}).get("lang") or ""
    if lang in DEFAULT_PLURAL_FORMS:
        return DEFAULT_PLURAL_FORMS[lang]
    base = lang.split("_")[0]
    if base in DEFAULT_PLURAL_FORMS:
        return DEFAULT_PLURAL_FORMS[base]
    return DEFAULT_GENERIC


def plural_header(cfg: dict | None) -> str:
    n, expr = plural_forms(cfg)
    return f"nplurals={n}; plural={expr};"


def is_plural_unit(u: dict) -> bool:
    return bool(u.get("msgid_plural"))


def source_forms(u: dict, nplurals: int | None = None) -> list[str]:
    """English source for each plural slot: [msgid, msgid_plural, ...]."""
    if not is_plural_unit(u):
        return [u["msgid"]]
    n = nplurals or int(u.get("plural_forms") or len(u.get("msgstr_plural") or []) or 2)
    return [u["msgid"]] + [u["msgid_plural"]] * max(0, n - 1)


def english_forms(entry: dict, nplurals: int | None = None) -> str | list[str]:
    if not entry.get("msgid_plural"):
        return entry["msgid"]
    n = nplurals or int(entry.get("plural_forms") or len(entry.get("msgstr_plural") or []) or 2)
    return source_forms(entry, n)


def unit_done(u: dict) -> bool:
    if is_plural_unit(u):
        forms = u.get("msgstr_plural") or []
        n = int(u.get("plural_forms") or len(forms) or 0)
        return bool(forms) and len(forms) == n and all(isinstance(x, str) and x.strip() for x in forms)
    return isinstance(u.get("msgstr"), str) and bool(u["msgstr"].strip())


def unit_pairs(u: dict) -> list[tuple[str, str, str]]:
    """(english source, translation, form suffix) for each translated slot of a unit."""
    if not is_plural_unit(u):
        return [(u["msgid"], u.get("msgstr", ""), "")]
    forms = u.get("msgstr_plural") or []
    n = int(u.get("plural_forms") or len(forms) or 1)
    srcs = source_forms(u, n)
    pairs = []
    for k in range(min(n, len(forms))):
        tgt = forms[k]
        if not isinstance(tgt, str) or not tgt.strip():
            continue
        src = srcs[k] if k < len(srcs) else u["msgid_plural"]
        pairs.append((src, tgt, f" form[{k}]"))
    return pairs
