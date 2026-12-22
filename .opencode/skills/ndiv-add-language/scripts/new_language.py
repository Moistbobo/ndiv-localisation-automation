#!/usr/bin/env python3
"""Scaffold a new language workspace under translations/ for ndiv-localisation-automation.

Creates translations/ndiv_translation_<lang>/ with work/config.json, work/profile.json,
work/glossary.md, work/TRANSLATOR_BRIEF.md, work/speaker_map.md,
data/source.pot, requirements.txt, config.example.json and a README.md.

The scaffold is only a starting point: work/glossary.md, work/profile.json and the
language-specific parts of work/config.json (terms, names policy, install filename)
must be completed before the first bulk translation.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
ASSETS = SKILL_DIR / "assets"
LANG_RE = re.compile(r"^[a-z]{2,3}(_[A-Z]{2})?$")
VERSION_RE = re.compile(r"(\d+(?:\.\d+)+)")


def _find_repo(explicit: str | None) -> Path:
    start = Path(explicit).resolve() if explicit else Path.cwd().resolve()
    for cand in [start, *start.parents]:
        if (cand / "runner").is_dir() and (cand / "translations").is_dir():
            return cand
    raise SystemExit(
        "Run this from inside the ndiv-localisation-automation repository (or pass --repo <path>): "
        "no ancestor has both runner/ and translations/"
    )


def _pot_sort_key(path: Path):
    m = VERSION_RE.search(path.name)
    return tuple(int(part) for part in m.group(1).split(".")) if m else (0,)


def _latest_pot(repo: Path) -> Path:
    pots = sorted((repo / "pot").glob("ndiv-*.pot"), key=_pot_sort_key)
    if not pots:
        raise SystemExit("No pot/ndiv-*.pot found in the repo; pass --pot <file>")
    return pots[-1]


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _write_json(path: Path, data) -> None:
    _write(path, json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def _render_readme(lang: str, name: str) -> str:
    return f"""# {name} ({lang}) translation workspace

Never Die in Vain localisation workspace, driven by the `Localise` GitHub Actions workflow.
See the repository `README.md` for the pipeline; this folder holds everything the runner needs.

## Status

- Scaffolded with the `ndiv-add-language` skill. `work/glossary.md`, `work/profile.json` and the
  language-specific parts of `work/config.json` are **draft** and must be completed for {name} before the first
  bulk translation. The workspace starts with `"enabled": false` in `work/config.json`, so `plan` reports it but
  the workflow's translate matrix skips it; set `"enabled": true` once the documents are ready. A new language
  also needs one manual start: run **Actions → Localise → Run workflow** with `languages={lang}`; after the first
  translated PR merges, later POT pushes update it automatically.

## Contents

| Path | Purpose |
|---|---|
| `work/config.json` | language settings, names, term checks, `translation_version` |
| `work/profile.json` | mechanical validator/prompt rules (question mark, script, accents, transliteration traps) |
| `work/glossary.md` | binding terminology and style guide fed to the model |
| `work/speaker_map.md` | speaker code to character/gender map (language-neutral) |
| `work/TRANSLATOR_BRIEF.md` | translator instructions fed to the model |
| `out/{lang}.po` | the committed translations; not present until the first run |
| `data/`, `work/units.json`, `work/chunks/`, `work/maps/`, `work/translations/`, `dist/` | scratch files of a run, not committed |

## Before the first translation run

1. Fill `work/glossary.md` (terminology, ranks, names policy, tone).
2. Fill `work/profile.json` and `work/config.json` (`names`, `terms`, `keep_latin`).
3. Set `"enabled": true` in `work/config.json` once the documents are ready.
4. Verify the scaffold: `python .opencode/skills/ndiv-add-language/scripts/verify_language.py {lang}`

The first real run translates the whole catalogue for this language; consider starting with the workflow's
`limit` input so a partial draft PR gives you a reviewable sample first.
"""


def _utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv: list[str] | None = None) -> int:
    _utf8_stdio()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--lang", required=True, help="language code, e.g. la, fr, pt_BR")
    ap.add_argument("--name", required=True, help="language name shown to humans, e.g. Latin")
    ap.add_argument("--repo", help="repository root (default: search upward from the current directory)")
    ap.add_argument("--pot", help="POT file for data/source.pot (default: newest pot/ndiv-*.pot)")
    ap.add_argument("--po-language", help="PO Language label / in-game language name (default: --name)")
    ap.add_argument("--install-filename",
                    help="deliverable file pattern with {version}, e.g. 'Latina_{version}.po' (default: {lang}_{version}.po)")
    ap.add_argument("--translation-version", default="0",
                    help="starting translation_version (default: 0, so the first output is 1)")
    ap.add_argument("--profile", help="path to a profile JSON to start from (default: bundled generic profile)")
    ap.add_argument("--force", action="store_true",
                    help="rewrite scaffold files of an existing workspace (translations are kept)")
    ap.add_argument("--enabled", action="store_true",
                    help="let the workflow translate this language straight away (default: disabled until the draft docs are ready)")
    args = ap.parse_args(argv)

    lang = args.lang.strip()
    name = args.name.strip()
    if not LANG_RE.match(lang):
        raise SystemExit(f"--lang {lang!r} must match [a-z]{{2,3}}(\\_[A-Z]{{2}})? such as la, fr, zh_CN")
    if not name:
        raise SystemExit("--name must not be empty")

    repo = _find_repo(args.repo)
    ws = repo / "translations" / f"ndiv_translation_{lang}"
    if (ws / "work" / "config.json").exists() and not args.force:
        raise SystemExit(f"{ws} already has work/config.json; pass --force to rewrite the scaffold (translations are kept)")

    pot = Path(args.pot) if args.pot else _latest_pot(repo)
    if not pot.is_absolute():
        pot = repo / pot
    pot = pot.resolve()
    if not pot.is_file():
        raise SystemExit(f"POT not found: {pot}")

    profile_src = Path(args.profile).resolve() if args.profile else ASSETS / "profiles" / "generic.json"
    if not profile_src.is_file():
        raise SystemExit(f"profile not found: {profile_src}")
    profile = json.loads(_read(profile_src))
    profile["name"] = lang
    profile["language"] = name
    if not args.profile:
        profile["notes"] = (
            "TODO: before bulk translation, describe this language's register, spelling/script rules, "
            "punctuation and any variation choices here; keep it in sync with work/glossary.md."
        )

    cfg = json.loads(_read(ASSETS / "config.template.json"))
    install_filename = args.install_filename or cfg["install_filename"].replace("{lang}", lang)
    if "{version}" not in install_filename:
        raise SystemExit("--install-filename must contain {version}, e.g. 'Latina_{version}.po'")
    cfg.update({
        "lang": lang,
        "language_name": name,
        "po_language": args.po_language or name,
        "pot": "data/source.pot",
        "output": f"out/{lang}.po",
        "install_dir": "",
        "install_filename": install_filename.replace("{lang}", lang),
        "translation_version": args.translation_version,
        "enabled": bool(args.enabled),
    })

    for sub in ("data", "out", "releases", "work/chunks", "work/maps", "work/translations"):
        (ws / sub).mkdir(parents=True, exist_ok=True)
    shutil.copyfile(pot, ws / "data" / "source.pot")
    _write_json(ws / "work" / "config.json", cfg)
    _write_json(ws / "work" / "profile.json", profile)
    _write_json(ws / "config.example.json", json.loads(_read(ASSETS / "config.template.json")))

    repl = {"{{LANGUAGE}}": name, "{{LANG}}": lang}
    for src_name, dst_name in (("glossary.template.md", "glossary.md"),
                               ("translator_brief.template.md", "TRANSLATOR_BRIEF.md")):
        text = _read(ASSETS / src_name)
        for a, b in repl.items():
            text = text.replace(a, b)
        _write(ws / "work" / dst_name, text)
    _write(ws / "work" / "speaker_map.md", _read(ASSETS / "speaker_map.md"))
    _write(ws / "requirements.txt", _read(ASSETS / "requirements.txt"))
    _write(ws / "README.md", _render_readme(lang, name))

    print(f"Created {ws.relative_to(repo)} ({name}, {lang})")
    print(f"  POT snapshot: data/source.pot <- {pot.relative_to(repo) if pot.is_relative_to(repo) else pot}")
    print(f"  deliverable:  dist/{cfg['install_filename']} (version becomes a plain integer on each run)")
    print(f"  workflow:     {'ENABLED (new language: start it manually with workflow_dispatch languages=' + lang + ')' if cfg['enabled'] else 'disabled (draft); set enabled: true in work/config.json when ready, then start it manually with workflow_dispatch languages=' + lang}")
    print("Next:")
    print("  1. Fill work/glossary.md (terminology, ranks, names policy, tone).")
    print("  2. Fill work/profile.json and work/config.json (names, terms, keep_latin).")
    print(f"  3. Verify: python .opencode/skills/ndiv-add-language/scripts/verify_language.py {lang}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
