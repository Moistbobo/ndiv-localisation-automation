"""Plan which languages have pending work for a new POT (without touching the real workspaces)."""
from __future__ import annotations

import shutil
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

from .workspace import (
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

    def to_dict(self) -> dict:
        return asdict(self)


def _copy_workspace_for_scratch(src: Path, dst: Path) -> None:
    def ignore(_dir, names):
        return [n for n in names if n in _SCRATCH_IGNORE]

    shutil.copytree(src, dst, ignore=ignore)


def plan_language(repo: Path, lang: str, pot_path: Path) -> LanguagePlan:
    """Count pending player entries if `pot_path` replaced the workspace POT."""
    real = load_workspace(repo, lang)
    cfg = real.config
    with tempfile.TemporaryDirectory(prefix=f"loc-plan-{lang}-") as tmp:
        scratch_root = Path(tmp) / workspace_root(repo, lang).name
        _copy_workspace_for_scratch(workspace_root(repo, lang), scratch_root)
        scratch = Workspace(scratch_root)
        (scratch_root / "data").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(pot_path, scratch.pot_path)
        scratch.cli("build")
        units = scratch.units
    pending = len(pending_units(units))
    players = [u for u in units if u.get("layer") == "player"]
    return LanguagePlan(
        lang=lang,
        language_name=cfg.get("language_name", lang),
        pending=pending,
        player_total=len(players),
        translated=len(players) - pending,
        translation_version=cfg.get("translation_version", ""),
    )


def plan_all(repo: Path, pot_path: Path, languages: list[str] | None = None) -> list[LanguagePlan]:
    available = discover_languages(repo)
    if not available:
        raise ValueError(f"no ndiv_translation_*/work/config.json workspaces under {repo}")
    if languages:
        unknown = [lang for lang in languages if lang not in available]
        if unknown:
            raise ValueError(f"unknown language(s) {', '.join(unknown)}; available: {', '.join(available)}")
        selected = [lang for lang in available if lang in languages]
    else:
        selected = available
    pot_path = Path(pot_path)
    if not pot_path.is_file():
        raise FileNotFoundError(f"POT not found: {pot_path}")
    return [plan_language(repo, lang, pot_path) for lang in selected]


def github_matrix(plans: list[LanguagePlan]) -> dict:
    """Matrix payload for GitHub Actions: only languages with pending work."""
    return {
        "include": [
            {"lang": p.lang, "language_name": p.language_name, "pending": p.pending}
            for p in plans
            if p.pending > 0
        ]
    }


def render_plan(plans: list[LanguagePlan], pot_path: Path, pot_version: str) -> str:
    """Small markdown summary for the workflow job summary."""
    lines = [
        f"### Localisation plan — POT `{Path(pot_path).name}` (game version {pot_version or '?'})",
        "",
        "| Language | Name | Pending | Translated | Player entries | Translation version | Action |",
        "|---|---|---:|---:|---:|---|---|",
    ]
    for p in plans:
        action = "translate" if p.pending > 0 else "skip (up to date)"
        lines.append(
            f"| `{p.lang}` | {p.language_name} | {p.pending} | {p.translated} | {p.player_total} | "
            f"{p.translation_version or '—'} | {action} |"
        )
    lines.append("")
    return "\n".join(lines)
