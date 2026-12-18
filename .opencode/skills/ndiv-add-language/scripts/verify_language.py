#!/usr/bin/env python3
"""Verify a language workspace in ndiv-localisation-automation before committing it.

Checks the scaffold files, warns about unfinished drafts (glossary/profile/config), runs
`runner plan` for the language (scratch copy, no workspace mutation) and, unless
--skip-smoke is given, runs a short offline fake-provider translation on a temporary
copy of the workspace to prove the whole pipeline works for this language.

Exit code 0 = no errors (warnings allowed), 1 = errors found.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LANG_RE = re.compile(r"^[a-z]{2,3}(_[A-Z]{2})?$")
VERSION_RE = re.compile(r"(\d+(?:\.\d+)+)")
VERSION_LABEL_RE = re.compile(r"^(?:\d+|v?\d+\.\d+\.\d+)$")

REQUIRED_FILES = (
    "work/config.json",
    "work/profile.json",
    "work/glossary.md",
    "work/speaker_map.md",
    "work/TRANSLATOR_BRIEF.md",
    "tools/ndiv_loc.py",
    "data/source.pot",
)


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


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd, cwd=str(cwd), capture_output=True, text=True,
        encoding="utf-8", errors="replace",
        env={**__import__("os").environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"},
    )


def _utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv: list[str] | None = None) -> int:
    _utf8_stdio()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("lang", help="language code to verify, e.g. la")
    ap.add_argument("--repo", help="repository root (default: search upward from the current directory)")
    ap.add_argument("--pot", help="POT file to plan against (default: newest pot/ndiv-*.pot)")
    ap.add_argument("--limit", type=int, default=50,
                    help="entry budget for the offline fake-provider smoke test (default: 50)")
    ap.add_argument("--skip-smoke", action="store_true", help="skip the fake-provider translation smoke test")
    args = ap.parse_args(argv)

    lang = args.lang.strip()
    if not LANG_RE.match(lang):
        print(f"FAILED: {lang!r} is not a valid language code")
        return 1

    repo = _find_repo(args.repo)
    ws = repo / "translations" / f"ndiv_translation_{lang}"
    errors: list[str] = []
    warnings: list[str] = []

    if not ws.is_dir():
        print(f"FAILED: workspace {ws} does not exist (run new_language.py first)")
        return 1

    for rel in REQUIRED_FILES:
        if not (ws / rel).is_file():
            errors.append(f"missing required file: translations/ndiv_translation_{lang}/{rel}")
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        return 1

    def _load(path: Path):
        return json.loads(path.read_text(encoding="utf-8-sig"))

    try:
        cfg = _load(ws / "work" / "config.json")
        profile = _load(ws / "work" / "profile.json")
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAILED: cannot parse config.json/profile.json: {exc}")
        return 1

    # -- structure ----------------------------------------------------------
    if cfg.get("lang") != lang:
        errors.append(f"work/config.json lang={cfg.get('lang')!r} does not match folder language {lang!r}")
    if not str(cfg.get("language_name", "")).strip():
        errors.append("work/config.json language_name is empty")
    if not str(cfg.get("po_language", "")).strip():
        warnings.append("work/config.json has no po_language; exports will use lang as the PO Language label")
    install_filename = str(cfg.get("install_filename", ""))
    if "{version}" not in install_filename:
        errors.append("work/config.json install_filename must contain {version}, e.g. 'Latina_{version}.po'")
    if not VERSION_LABEL_RE.match(str(cfg.get("translation_version", ""))):
        errors.append("work/config.json translation_version must be an integer or legacy vM.m.p label")
    for key, kind in (("names", list), ("terms", list), ("keep_latin", list), ("placeholder_exceptions", list)):
        if not isinstance(cfg.get(key, []), kind):
            errors.append(f"work/config.json {key} must be a JSON array")

    ja_tool = repo / "translations" / "ndiv_translation_ja" / "tools" / "ndiv_loc.py"
    tool = ws / "tools" / "ndiv_loc.py"
    if ja_tool.is_file() and hashlib.sha256(tool.read_bytes()).hexdigest() != hashlib.sha256(ja_tool.read_bytes()).hexdigest():
        errors.append(
            "tools/ndiv_loc.py differs from translations/ndiv_translation_ja/tools/ndiv_loc.py; "
            "refresh it with a byte-identical copy so validate/repair-map are supported"
        )

    # -- draft warnings -----------------------------------------------------
    glossary = (ws / "work" / "glossary.md").read_text(encoding="utf-8-sig")
    if "**draft" in glossary or "{{LANGUAGE}}" in glossary or "{{LANG}}" in glossary:
        warnings.append("work/glossary.md still looks like the draft template; fill it before bulk translation")
    if "TODO" in str(profile.get("notes", "")):
        warnings.append("work/profile.json notes still contain TODO")
    if not cfg.get("terms"):
        warnings.append("work/config.json terms is empty; add regex term checks once the glossary is agreed")
    brief = (ws / "work" / "TRANSLATOR_BRIEF.md").read_text(encoding="utf-8-sig")
    if "{{LANGUAGE}}" in brief or "{{LANG}}" in brief:
        errors.append("work/TRANSLATOR_BRIEF.md still contains unreplaced {{LANGUAGE}}/{{LANG}} placeholders")
    enabled = cfg.get("enabled", True) is not False
    docs_draft = ("**draft" in glossary or "TODO" in str(profile.get("notes", "")) or not cfg.get("terms"))
    if enabled and docs_draft:
        warnings.append("workspace is enabled (enabled: true) but its glossary/profile/terms still look draft; "
                        "the next POT push would translate with the draft documents")
    if not enabled and not docs_draft:
        warnings.append("workspace documents look complete but enabled is false; set enabled: true so the "
                        "workflow schedules this language")

    print(f"Workspace: translations/ndiv_translation_{lang} ({cfg.get('language_name', '?')})")
    print(f"  config: lang={cfg.get('lang')} po_language={cfg.get('po_language')!r} "
          f"install_filename={install_filename!r} translation_version={cfg.get('translation_version')!r} "
          f"enabled={cfg.get('enabled', True)}")
    print(f"  profile: {profile.get('name')!r} target_script={profile.get('target_script_regex')!r} "
          f"forbid_ascii_question={profile.get('forbid_ascii_question')}")
    print(f"  scaffold: {len(cfg.get('names', []))} names, {len(cfg.get('terms', []))} terms, "
          f"{len(cfg.get('keep_latin', []))} keep_latin, {len(cfg.get('placeholder_exceptions', []))} placeholder_exceptions")

    pot = Path(args.pot) if args.pot else sorted((repo / "pot").glob("ndiv-*.pot"), key=_pot_sort_key)[-1]
    if not pot.is_absolute():
        pot = repo / pot
    pot = pot.resolve()
    if not pot.is_file():
        errors.append(f"POT not found: {pot}")
    version_match = VERSION_RE.search(pot.name)
    pot_version = version_match.group(1) if version_match else "0.0.0"

    # -- runner plan (scratch copy; does not mutate the workspace) ----------
    plan_pending = None
    if not any(e.startswith("POT not found") for e in errors):
        with tempfile.TemporaryDirectory(prefix=f"loc-verify-plan-{lang}-") as tmp:
            plan_path = Path(tmp) / "plan.json"
            proc = _run(
                [sys.executable, "-m", "runner", "plan", "--repo", str(repo), "--pot", str(pot),
                 "--languages", lang, "--out", str(plan_path)],
                repo,
            )
            if proc.returncode != 0 or not plan_path.is_file():
                errors.append(
                    "runner plan failed for this language:\n" + (proc.stderr or proc.stdout or "").strip()[:1200]
                )
            else:
                plans = json.loads(plan_path.read_text(encoding="utf-8")).get("plans", [])
                if not plans:
                    errors.append("runner plan did not return a plan for this language")
                else:
                    p = plans[0]
                    plan_pending = p.get("pending")
                    print(f"  plan ({pot.name}, game version {pot_version}): pending={p.get('pending')} "
                          f"translated={p.get('translated')}/{p.get('player_total')} "
                          f"validation_errors={p.get('validation_errors')} version={p.get('translation_version')}")

    # -- offline fake-provider smoke test on a temporary copy ---------------
    if not args.skip_smoke and not any("missing required file" in e for e in errors):
        with tempfile.TemporaryDirectory(prefix=f"loc-verify-smoke-{lang}-") as tmp:
            temp_repo = Path(tmp) / "repo"
            temp_ws = temp_repo / "translations" / f"ndiv_translation_{lang}"
            shutil.copytree(ws, temp_ws)
            reports = Path(tmp) / "reports"
            proc = _run(
                [sys.executable, "-m", "runner", "run", "--repo", str(temp_repo), "--pot", str(pot),
                 "--lang", lang, "--pot-version", pot_version, "--provider", "fake",
                 "--limit", str(args.limit), "--dry-run", "--report-dir", str(reports)],
                repo,
            )
            report_path = reports / f"{lang}.json"
            if proc.returncode != 0 or not report_path.is_file():
                errors.append(
                    "offline fake-provider smoke run failed:\n" + (proc.stderr or proc.stdout or "").strip()[-1500:]
                )
            else:
                rep = json.loads(report_path.read_text(encoding="utf-8"))
                moved = max(0, int(rep.get("pending_before") or 0) - int(rep.get("pending_after") or 0))
                print(f"  smoke (fake provider, limit {args.limit}, temp copy): status={rep.get('status')} "
                      f"pending_before={rep.get('pending_before')} translated={moved} "
                      f"pending_after={rep.get('pending_after')} version={rep.get('previous_version')}->{rep.get('translation_version')}")
                if rep.get("status") not in ("partial", "updated"):
                    warnings.append(f"smoke run status was {rep.get('status')!r} (expected partial or updated)")

    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    if errors:
        print(f"FAILED: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"OK: {lang} scaffold verified ({len(warnings)} warning(s)); "
          f"first real run will translate {plan_pending if plan_pending is not None else 'the pending'} pending entry(ies)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
