"""Prepare GitHub release notes and assets for a push to the release branch."""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from .pot import derive_pot_version
from .workspace import discover_languages, load_workspace

RELEASE_NOTES_DIR = Path(".github") / "release_notes"
RELEASE_DOWNLOAD_URL = (
    "https://github.com/Moistbobo/ndiv-localisation-automation/releases/download/{tag}/{asset}"
)

ENGLISH_NOTICE = """AI-generated translations for NDIV {game_version}.

### Installing
- Download the `.zip` for your language below and extract the `.po` file into your `user-dropbox` folder (requires 0.7.6+)
- Switch to the language under **Settings > Gameplay > Language**"""


@dataclass
class ReleaseLanguage:
    lang: str
    language_name: str
    po_language: str
    translation_version: str
    asset_name: str
    po_name: str
    source_po: Path


def latest_game_version(repo: Path) -> str:
    """Game version from the newest pot/ndiv-<version>.pot (numeric, not lexical)."""
    candidates: list[tuple[tuple[int, ...], str]] = []
    for path in (Path(repo) / "pot").glob("ndiv-*.pot"):
        try:
            version = derive_pot_version(path)
        except ValueError:
            continue
        candidates.append((tuple(int(part) for part in version.split(".")), version))
    if not candidates:
        raise ValueError(f"no pot/ndiv-<version>.pot file under {Path(repo) / 'pot'}")
    return max(candidates)[1]


def available_languages(repo: Path) -> list:
    """Enabled workspaces that already contain a translated catalogue."""
    workspaces = []
    for lang in discover_languages(repo):
        ws = load_workspace(repo, lang)
        cfg = ws.config
        if not cfg.get("enabled", True):
            continue
        if not ws.has_translations():
            continue
        workspaces.append(ws)
    return workspaces


def _release_notes(repo: Path, lang: str, values: dict[str, str]) -> str:
    path = Path(repo) / RELEASE_NOTES_DIR / f"{lang}.md"
    if not path.is_file():
        raise ValueError(
            f"missing {path}: add the notice and installation instructions translated for {lang!r} "
            f"(use {{game_version}}, {{asset_name}} and {{asset_url}} for the release details)"
        )
    text = path.read_text(encoding="utf-8").strip()
    for key, value in values.items():
        text = text.replace("{" + key + "}", value)
    return text


def _with_notes(section: str, notes: str) -> str:
    """Put the notes in place of a notice's text, keeping its title and installation steps."""
    if not notes:
        return section
    intro, heading, steps = section.partition("\n### ")
    title = [line for line in intro.split("\n") if line.startswith("## ")]
    return "\n\n".join([*title, notes]) + ("\n" + heading + steps if heading else "")


def prepare_release(
    repo: Path,
    *,
    tag: str,
    out_dir: Path,
    game_version: str | None = None,
    notes: str = "",
    translator: Callable[[str, dict[str, str]], dict[str, str]] | None = None,
) -> dict:
    """Write notes, title and one .po zip per available language into out_dir.

    `notes` are this release's notes in English; `translator` turns them into {lang: text}.
    """
    repo = Path(repo)
    out_dir = Path(out_dir)
    tag = str(tag).strip()
    if not re.fullmatch(r"\d+", tag):
        raise ValueError(f"release tag must be a unix timestamp (digits only): {tag!r}")
    game_version = game_version or latest_game_version(repo)
    out_dir.mkdir(parents=True, exist_ok=True)

    languages: list[ReleaseLanguage] = []
    for ws in available_languages(repo):
        cfg = ws.config
        version = str(cfg.get("translation_version", "")).strip()
        if not version:
            raise ValueError(f"workspace {ws.root} has no translation_version")
        po_name = ws.install_name(version)
        asset_name = f"{ws.lang}_{version}.zip"
        data = ws.out_po.read_bytes()
        zip_path = out_dir / asset_name
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            zf.writestr(po_name, data)
        languages.append(
            ReleaseLanguage(
                lang=ws.lang,
                language_name=str(cfg.get("language_name", ws.lang)),
                po_language=str(cfg.get("po_language", ws.lang)),
                translation_version=version,
                asset_name=asset_name,
                po_name=po_name,
                source_po=ws.out_po,
            )
        )
    if not languages:
        raise ValueError("no available languages: enable a workspace with a translated out/<lang>.po first")

    translations: dict[str, str] = {}
    if notes:
        if translator is None:
            raise ValueError("release notes need a translator")
        translations = translator(notes, {item.lang: item.po_language for item in languages})

    sections = [_with_notes(ENGLISH_NOTICE.format(game_version=game_version), notes)]
    asset_urls = {
        item.lang: RELEASE_DOWNLOAD_URL.format(tag=tag, asset=item.asset_name)
        for item in languages
    }
    for item in languages:
        section = _release_notes(
            repo,
            item.lang,
            {
                "game_version": game_version,
                "asset_name": item.asset_name,
                "asset_url": asset_urls[item.lang],
            },
        )
        sections.append(_with_notes(section, translations.get(item.lang, "")))
    files = "\n".join(
        f"- [{item.asset_name}]({asset_urls[item.lang]}) — contains `{item.po_name}` "
        f"({item.language_name} / {item.po_language})"
        for item in languages
    )
    body = "\n\n---\n\n".join(sections) + f"\n\n---\n\n**Files**\n{files}\n"
    title = f"NDIV {game_version} translations {tag}"

    notes_path = out_dir / "notes.md"
    title_path = out_dir / "title.txt"
    assets_path = out_dir / "assets.txt"
    manifest_path = out_dir / "manifest.json"
    notes_path.write_text(body, encoding="utf-8")
    title_path.write_text(title + "\n", encoding="utf-8")
    assets_path.write_text("".join(f"{out_dir / item.asset_name}\n" for item in languages), encoding="utf-8")
    manifest = {
        "tag": tag,
        "title": title,
        "game_version": game_version,
        "notes": str(notes_path),
        "release_notes": notes,
        "translations": translations,
        "languages": [
            {
                "lang": item.lang,
                "language_name": item.language_name,
                "po_language": item.po_language,
                "translation_version": item.translation_version,
                "asset": str(out_dir / item.asset_name),
                "zip_entry": item.po_name,
                "source_po": str(item.source_po),
            }
            for item in languages
        ],
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m runner.release", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare", help="write release notes, title and language zip assets")
    p.add_argument("--repo", default=".", help="repository root")
    p.add_argument("--tag", default=None, help="unix timestamp to use as tag/title version (default: now)")
    p.add_argument("--game-version", default=None, help="NDIV version (default: newest pot/ndiv-*.pot)")
    p.add_argument("--out-dir", required=True, help="directory for notes.md, title.txt, assets.txt and zips")
    args = parser.parse_args(argv)
    tag = args.tag or str(int(time.time()))
    try:
        manifest = prepare_release(
            Path(args.repo), tag=tag, out_dir=Path(args.out_dir), game_version=args.game_version
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
