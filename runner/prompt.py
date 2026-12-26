"""Build the system (static) and user (batch) prompts from workspace documents."""
from __future__ import annotations

import json
from pathlib import Path

from .plurals import plural_forms
from .workspace import Workspace

REFERENCE_FILES = ("TRANSLATOR_BRIEF.md", "glossary.md", "speaker_map.md")


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return ""


def build_static_prompt(ws: Workspace) -> str:
    """The cacheable prefix: role, rules, output contract, and the language's reference docs."""
    cfg = ws.config
    profile = ws.profile
    name = cfg.get("language_name", cfg.get("lang", ws.lang))
    lang = cfg.get("lang", ws.lang)
    nplurals, plural_expr = plural_forms(cfg)

    rules = [
        f"You are the translation engine for the {name} ({lang}) localisation of the game Never Die in Vain.",
        "You receive a batch of player-facing English strings as JSON and return their translations as one JSON object.",
        "",
        "## Output contract (mandatory)",
        '- Reply with exactly one JSON object and nothing else: {"translations": {"<i>": "<translation>", ...}}.',
        '- Each "<i>" is the entry\'s "i" value written as a string. Include every entry of the batch exactly once; no other keys.',
        "- No markdown fences, no commentary, no explanations outside the JSON.",
        "",
        "## Plural entries",
        f"- This language has {nplurals} plural form(s): Plural-Forms: nplurals={nplurals}; plural={plural_expr};",
        '- A plural entry has "msgid_plural" and "plural_forms": N. Return its translation as a JSON array of exactly N '
        'strings in gettext order msgstr[0] .. msgstr[N-1] (the singular form uses "msgid", plural forms use "msgid_plural").',
        "- Every plural form must keep the source's placeholders, newlines, face tags and whitespace rules. Non-plural entries stay a single string.",
        "",
        "## Translation rules",
        "- Follow the glossary, speaker map, profile and term checks below; they are binding.",
        "- Preserve the exact number of newlines, leading/trailing whitespace, the order and spelling of every placeholder "
        "(%s, %d, %02d, %+.1f, %%, {name}, [E], <...>), and any leading face tag such as [sad] in English.",
        "- Keep Japanese characters that appear in the source exactly where they are; translate only the English part.",
        "- Keep proper names, callsigns, model codes, operation names and acronyms in Latin as the source does, unless the "
        "glossary says otherwise.",
        "- If an entry is plainly machine text, an internal key, a fixed name, or should stay English, return the English "
        "source unchanged (never an empty string).",
    ]
    if profile.get("forbid_ascii_question"):
        rules.append(
            f"- Write questions with the language's question mark {profile.get('question_mark', '?')!r}; "
            "never an ASCII '?' outside placeholders unless the translation is identical to the English source."
        )
    if profile.get("notes"):
        rules.append(f"- Profile notes: {profile['notes']}")
    rules.append(
        "- The workflow instructions in the reference documents below describe the manual workspace process; ignore "
        "them. Your only output is the JSON object for the batch you are given."
    )

    parts = ["\n".join(rules)]

    docs = []
    for fname in REFERENCE_FILES:
        text = _read(ws.work / fname)
        if text:
            title = fname.replace("TRANSLATOR_BRIEF.md", "Translator brief").replace(".md", "").replace("_", " ").title()
            docs.append(f"## {title} ({fname})\n\n{text}")
    parts.append("# Reference documents (binding)\n\n" + "\n\n".join(docs))

    prof = {k: v for k, v in profile.items() if k != "notes"}
    parts.append("## Profile (work/profile.json)\n\n```json\n" + json.dumps(prof, ensure_ascii=False, indent=1) + "\n```")

    checks = []
    terms = cfg.get("terms", [])
    if terms:
        lines = ["Term checks: when the source matches the regex, the translation must match its target regex:"]
        for t in terms:
            lines.append(f"- {t.get('label', '')}: source /{t.get('source', '')}/ -> target /{t.get('target', '')}/")
        checks.append("\n".join(lines))
    keep = cfg.get("keep_latin", [])
    if keep:
        lines = ["Terms that stay in Latin: when the source matches, the translation must still match:"]
        for k in keep:
            lines.append(f"- {k.get('label', '')}: source /{k.get('source', '')}/ -> target /{k.get('target', '')}/")
        checks.append("\n".join(lines))
    if checks:
        parts.append("## Mechanical checks\n\n" + "\n\n".join(checks))

    return "\n\n".join(parts) + "\n"


def entry_payload(entry: dict) -> dict:
    item = {"i": entry["i"], "msgid": entry["msgid"]}
    for key in ("msgid_plural", "plural_forms", "main", "speaker_name", "refs", "comment"):
        value = entry.get(key)
        if value:
            item[key] = value
    if entry.get("reworded_from"):
        item["reworded_from"] = entry["reworded_from"]
    if entry.get("previous_translation"):
        item["previous_translation"] = entry["previous_translation"]
    if entry.get("problem"):
        item["problem"] = entry["problem"]
    return item


def build_user_prompt(entries: list[dict]) -> str:
    payload = [entry_payload(e) for e in entries]
    note = ""
    if any(e.get("problem") for e in entries):
        note = (
            'Entries with a "problem" field need a corrected translation; "previous_translation" is the '
            "previous attempt. Fix the problem while preserving the source's placeholders, whitespace, "
            "newlines and face tags.\n\n"
        )
    if any(e.get("reworded_from") for e in entries):
        note += (
            'Entries with "reworded_from" replace an earlier English string that was already translated. Keep the '
            "wording of that translation and change only what the English changed.\n\n"
        )
    if any(e.get("msgid_plural") for e in entries):
        note += (
            'Entries with "msgid_plural" and "plural_forms": N must be returned as a JSON array of exactly N '
            "translation strings in msgstr[0]..msgstr[N-1] order.\n\n"
        )
    return (
        f"Translate these {len(payload)} entries into the target language.\n\n"
        + note
        + json.dumps(payload, ensure_ascii=False, indent=1)
        + '\n\nReturn the JSON object {"translations": {"<i>": "<translation>", ...}} covering every "i" above.'
    )
