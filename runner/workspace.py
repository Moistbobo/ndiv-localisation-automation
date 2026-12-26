"""Access to a localisation workspace: files, config, and its ndiv_loc.py CLI."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import polib

from .plurals import unit_done

WORKSPACES_DIR = "translations"
WORKSPACE_PREFIX = "ndiv_translation_"
REPO_ROOT = Path(__file__).resolve().parents[1]
CLI_SCRIPT = REPO_ROOT / "tools" / "ndiv_loc.py"


class CliError(RuntimeError):
    """ndiv_loc.py exited non-zero."""

    def __init__(self, args: list[str], result: "CommandResult"):
        self.args = args
        self.result = result
        super().__init__(f"ndiv_loc.py {' '.join(args)} failed (exit {result.returncode}): {result.output[:800]}")


@dataclass
class CommandResult:
    args: list[str]
    returncode: int
    stdout: str
    stderr: str

    @property
    def output(self) -> str:
        return "\n".join(part for part in (self.stdout.strip(), self.stderr.strip()) if part)


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def discover_languages(repo: Path) -> list[str]:
    """Language codes that have a workspace under translations/, in directory order."""
    repo = Path(repo)
    langs = []
    base = repo / WORKSPACES_DIR
    if not base.is_dir():
        return langs
    for child in sorted(base.glob(f"{WORKSPACE_PREFIX}*")):
        if (child / "work" / "config.json").is_file():
            langs.append(child.name[len(WORKSPACE_PREFIX):])
    return langs


def workspace_root(repo: Path, lang: str) -> Path:
    return Path(repo) / WORKSPACES_DIR / f"{WORKSPACE_PREFIX}{lang}"


def load_workspace(repo: Path, lang: str) -> "Workspace":
    root = workspace_root(repo, lang)
    if not (root / "work" / "config.json").is_file():
        available = ", ".join(discover_languages(repo)) or "none"
        raise FileNotFoundError(
            f"no {WORKSPACES_DIR}/{WORKSPACE_PREFIX}{lang} workspace under {repo} (available: {available})"
        )
    return Workspace(root)


def pending_units(units: list[dict]) -> list[dict]:
    return [u for u in units if u.get("layer") == "player" and not unit_done(u)]


def layer_counts(units: list[dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for u in units:
        layer = u.get("layer", "?")
        counts[layer] = counts.get(layer, 0) + 1
    return counts


class Workspace:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.work = self.root / "work"

    # -- config -----------------------------------------------------------
    @property
    def config(self) -> dict:
        return read_json(self.work / "config.json")

    @property
    def profile(self) -> dict:
        return read_json(self.work / "profile.json")

    @property
    def lang(self) -> str:
        return self.config["lang"]

    def save_config(self, cfg: dict) -> None:
        write_json(self.work / "config.json", cfg)

    # -- fix requests -----------------------------------------------------
    @property
    def fix_requests_path(self) -> Path:
        return self.work / "fix_requests.json"

    def load_fix_requests(self) -> list[dict]:
        its = self.fix_requests_path
        if not its.is_file():
            return []
        data = read_json(its)
        if isinstance(data, dict):
            requests = data.get("requests", [])
        elif isinstance(data, list):
            requests = data
        else:
            raise ValueError(f"{its} must contain a JSON object with a 'requests' list")
        if not isinstance(requests, list):
            raise ValueError(f"{its}: 'requests' must be a list")
        return [dict(item) for item in requests if isinstance(item, dict)]

    def open_fix_requests(self) -> list[dict]:
        return [r for r in self.load_fix_requests() if str(r.get("status", "open")) == "open"]

    def save_fix_requests(self, requests: list[dict]) -> None:
        write_json(self.fix_requests_path, {"requests": requests})

    def adopt_applied_fixes(self, others: list[dict]) -> None:
        """Mark open requests that `others` (the open PR's file) already applied, so they do not run twice."""
        def key(req: dict) -> tuple:
            return req.get("msgid"), req.get("problem") or "", req.get("translation") or ""

        applied = {key(r): r for r in others if r.get("status") == "applied"}
        requests = self.load_fix_requests()
        merged = [applied.get(key(r), r) if str(r.get("status", "open")) == "open" else r for r in requests]
        if merged != requests:
            self.save_fix_requests(merged)

    # -- data -------------------------------------------------------------
    @property
    def units(self) -> list[dict]:
        return read_json(self.work / "units.json")

    @property
    def pot_path(self) -> Path:
        return self.root / self.config.get("pot", "data/source.pot")

    @property
    def out_po(self) -> Path:
        return self.root / self.config.get("output", f"out/{self.lang}.po")

    def has_translations(self) -> bool:
        """True when the committed catalogue holds at least one translated entry."""
        if not self.out_po.is_file():
            return False
        for e in polib.pofile(str(self.out_po)):
            if not e.msgid:
                continue
            if e.msgstr.strip():
                return True
            if e.msgid_plural and any(str(v).strip() for v in (e.msgstr_plural or {}).values()):
                return True
        return False

    def install_name(self, version: str) -> str:
        cfg = self.config
        name = cfg.get("install_filename", "{lang}_{version}.po")
        name = name.replace("{lang}", self.lang).replace("{version}", version)
        if "{" in name or "}" in name:
            raise ValueError(f"unresolved placeholder in install_filename: {name!r}")
        return name

    # -- CLI --------------------------------------------------------------
    def cli(self, *args: str, check: bool = True) -> CommandResult:
        """Run the shared tools/ndiv_loc.py with --root pointing here."""
        script = CLI_SCRIPT
        if not script.is_file():
            raise CliError(list(args), CommandResult(list(args), 2, "", f"missing {script}"))
        cmd = [sys.executable, str(script), "--root", str(self.root), *args]
        env = dict(os.environ)
        env["PYTHONUTF8"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        proc = subprocess.run(
            cmd, cwd=str(self.root), capture_output=True, text=True,
            encoding="utf-8", errors="replace", env=env,
        )
        result = CommandResult(list(args), proc.returncode, proc.stdout or "", proc.stderr or "")
        if check and result.returncode != 0:
            raise CliError(list(args), result)
        return result


def install_pot(ws: Workspace, pot_path: Path) -> None:
    """Copy the POT being localised into the workspace (a scratch copy; pot/ holds the originals)."""
    ws.pot_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(pot_path, ws.pot_path)
