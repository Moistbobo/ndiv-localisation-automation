"""Plan which languages have pending work for a new POT (without touching the real workspaces)."""
from __future__ import annotations

import re
import shutil
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

from .workspace import (
    WORKSPACES_DIR,
    WORKSPACE_PREFIX,
    CliError,
    Workspace,
    discover_languages,
    load_workspace,
    pending_units,
    workspace_root,
)

# Directories not needed to run `build` in the scratch copy.
_SCRATCH_IGNORE = {"__pycache__", ".venv", ".git", "out", "dist", "releases", "maps", "translations", "chunks"}


@dataclass
class LanguagePlan:
    lang: str
    language_name: str
    pending: int
    player_total: int
    translated: int
    translation_version: str = ""
    validation_errors: int = 0
    enabled: bool = True
    is_new: bool = False
    allow_new: bool = False
    fix_requests: int = 0

    def to_dict(self) -> dict:
        return asdict(self)


def _copy_workspace_for_scratch(src: Path, dst: Path) -> None:
    def ignore(_dir, names):
        return [n for n in names if n in _SCRATCH_IGNORE]

    shutil.copytree(src, dst, ignore=ignore)


def _has_existing_translations(ws: Workspace) -> bool:
    """True when the real workspace already holds at least one translated player entry.

    A completely new language workspace has no `work/units.json` yet, or only untranslated
    entries, so it needs an explicit manual start before it enters the automatic matrix.
    """
    units_file = ws.work / "units.json"
    if not units_file.is_file():
        return False
    try:
        units = ws.units
    except (OSError, ValueError):
        return False
    return any((u.get("msgstr") or "").strip() for u in units if u.get("layer") == "player")


def plan_language(
    repo: Path,
    lang: str,
    pot_path: Path,
    *,
    allow_new: bool = False,
    inline_fix: bool = False,
) -> LanguagePlan:
    """Count pending player entries if `pot_path` replaced the workspace POT."""
    real = load_workspace(repo, lang)
    cfg = real.config
    is_new = not _has_existing_translations(real)
    fix_requests = len(real.open_fix_requests()) + (1 if inline_fix else 0)
    with tempfile.TemporaryDirectory(prefix=f"loc-plan-{lang}-") as tmp:
        scratch_root = Path(tmp) / workspace_root(repo, lang).name
        _copy_workspace_for_scratch(workspace_root(repo, lang), scratch_root)
        scratch = Workspace(scratch_root)
        (scratch_root / "data").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(pot_path, scratch.pot_path)
        scratch.cli("build")
        units = scratch.units
        pending = len(pending_units(units))
        validation_errors = 0
        if pending == 0:
            # Nothing to translate: still check the kept catalogue so old validator errors get repaired.
            try:
                scratch.cli("export")
                scratch.cli("validate", "--complete", check=False)
                report = scratch_root / "out" / "validate_report.txt"
                if report.exists():
                    lines = report.read_text(encoding="utf-8").splitlines()
                    if len(lines) > 1:
                        m = re.search(r"errors:\s*(\d+)", lines[1])
                        if m:
                            validation_errors = int(m.group(1))
            except CliError:
                validation_errors = 1
    players = [u for u in units if u.get("layer") == "player"]
    return LanguagePlan(
        lang=lang,
        language_name=cfg.get("language_name", lang),
        pending=pending,
        player_total=len(players),
        translated=len(players) - pending,
        translation_version=cfg.get("translation_version", ""),
        validation_errors=validation_errors,
        enabled=cfg.get("enabled", True) is not False,
        is_new=is_new,
        allow_new=bool(allow_new and is_new),
        fix_requests=fix_requests,
    )


def plan_all(
    repo: Path,
    pot_path: Path,
    languages: list[str] | None = None,
    *,
    allow_new: bool = False,
    inline_fix_lang: str | None = None,
) -> list[LanguagePlan]:
    """Plan the selected languages.

    `allow_new` only takes effect together with an explicit `languages` selection: naming a
    brand-new language is the manual start that lets it past the new-language gate.
    `inline_fix_lang` counts a transient manual fix request (workflow_dispatch) as fix work.
    """
    available = discover_languages(repo)
    if not available:
        raise ValueError(f"no {WORKSPACES_DIR}/{WORKSPACE_PREFIX}*/work/config.json workspaces under {repo}")
    if languages:
        unknown = [lang for lang in languages if lang not in available]
        if unknown:
            raise ValueError(f"unknown language(s) {', '.join(unknown)}; available: {', '.join(available)}")
        selected = [lang for lang in available if lang in languages]
    else:
        selected = available
    explicit = set(languages or [])
    if inline_fix_lang and inline_fix_lang not in selected:
        raise ValueError(f"--fix-lang {inline_fix_lang!r} is not among the selected languages: {', '.join(selected)}")
    pot_path = Path(pot_path)
    if not pot_path.is_file():
        raise FileNotFoundError(f"POT not found: {pot_path}")
    return [
        plan_language(
            repo, lang, pot_path,
            allow_new=allow_new and lang in explicit,
            inline_fix=bool(inline_fix_lang == lang),
        )
        for lang in selected
    ]


def _has_work(p: LanguagePlan) -> bool:
    return p.pending > 0 or p.validation_errors > 0 or p.fix_requests > 0


def github_matrix(plans: list[LanguagePlan]) -> dict:
    """Matrix payload: enabled languages with work; new languages only after a manual start."""
    return {
        "include": [
            {"lang": p.lang, "language_name": p.language_name, "pending": p.pending}
            for p in plans
            if p.enabled and (not p.is_new or p.allow_new) and _has_work(p)
        ]
    }


def render_plan(plans: list[LanguagePlan], pot_path: Path, pot_version: str) -> str:
    """Small markdown summary for the workflow job summary."""
    lines = [
        f"### Localisation plan — POT `{Path(pot_path).name}` (game version {pot_version or '?'})",
        "",
        "| Language | Name | Pending | Translated | Player entries | Translation version | Fix requests | Action |",
        "|---|---|---:|---:|---:|---|---:|---|",
    ]
    for p in plans:
        if not p.enabled:
            action = "skip (disabled: set enabled true in work/config.json when ready)"
        elif p.is_new and not p.allow_new:
            action = "skip (new language: manual start required; dispatch with languages=" + p.lang + ")"
        elif _has_work(p):
            parts = []
            if p.pending > 0:
                parts.append("translate")
            if p.fix_requests > 0:
                parts.append(f"apply {p.fix_requests} fix request(s)")
            if p.validation_errors > 0:
                parts.append(f"repair validation ({p.validation_errors} error(s))")
            action = " + ".join(parts)
        else:
            action = "skip (up to date)"
        lines.append(
            f"| `{p.lang}` | {p.language_name} | {p.pending} | {p.translated} | {p.player_total} | "
            f"{p.translation_version or '—'} | {p.fix_requests} | {action} |"
        )
    lines.append("")
    return "\n".join(lines)
