"""Publish a finished language run as a branch + pull request (one PR per language)."""
from __future__ import annotations

import json
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .models import LanguageRun
from .workspace import WORKSPACES_DIR, WORKSPACE_PREFIX


class PublishError(RuntimeError):
    pass


@dataclass
class PublishResult:
    branch: str
    url: str | None
    draft: bool


def branch_name(run: LanguageRun) -> str:
    return f"loc/{run.lang}/{run.pot_version}"


@dataclass
class Resume:
    """Work already committed on a language PR that is still open."""
    catalogue: str
    fix_requests: list[dict]


def _run(cmd: list[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()[:500]
        raise PublishError(f"{' '.join(cmd[:4])} failed ({proc.returncode}): {detail}")
    return proc


def open_pr_work(repo: Path, lang: str, pot_version: str, *, remote: str = "origin", runner=_run) -> Resume | None:
    """Catalogue and fix requests on loc/<lang>/<version> while its PR is open, else None.

    Merged and closed PRs are ignored: their branch may hold older text than the base branch.
    """
    branch = f"loc/{lang}/{pot_version}"
    listed = runner(["gh", "pr", "list", "--head", branch, "--state", "open", "--json", "number"], repo)
    if not json.loads(listed.stdout or "[]"):
        return None
    ref = f"refs/remotes/{remote}/{branch}"
    ws_rel = f"{WORKSPACES_DIR}/{WORKSPACE_PREFIX}{lang}"
    runner(["git", "fetch", remote, f"+{branch}:{ref}"], repo)
    catalogue = runner(["git", "show", f"{ref}:{ws_rel}/out/{lang}.po"], repo, check=False)
    if catalogue.returncode != 0:
        return None
    fixes = runner(["git", "show", f"{ref}:{ws_rel}/work/fix_requests.json"], repo, check=False)
    data = json.loads(fixes.stdout) if fixes.returncode == 0 else {}
    return Resume(catalogue.stdout, data.get("requests", []) if isinstance(data, dict) else data)


def publish_run(
    repo: Path,
    run: LanguageRun,
    body: str,
    *,
    base: str = "main",
    remote: str = "origin",
    runner=_run,
) -> PublishResult:
    """Commit the workspace changes to loc/<lang>/<game-version> and open/update its PR.

    A run whose status is not "updated" is published as a draft PR carrying the report.
    """
    repo = Path(repo)
    branch = run.branch or branch_name(run)
    draft = run.status != "updated"
    ws_rel = f"{WORKSPACES_DIR}/{WORKSPACE_PREFIX}{run.lang}"

    # Refresh the remote-tracking ref (if any) so --force-with-lease is accurate on re-runs.
    runner(["git", "fetch", "origin", f"{branch}:refs/remotes/{remote}/{branch}"], repo, check=False)
    runner(["git", "checkout", "-B", branch], repo)
    runner(["git", "add", "-A", "--", ws_rel], repo)
    staged = runner(["git", "diff", "--cached", "--quiet"], repo, check=False)
    if staged.returncode == 0:
        raise PublishError(f"nothing to publish for {run.lang}: no changes under {ws_rel}")
    message = f"loc({run.lang}): NDIV {run.pot_version} -> {run.translation_version}"
    runner(["git", "commit", "-m", message], repo)
    runner(["git", "push", "--force-with-lease", "-u", remote, branch], repo)

    title = f"Localisation {run.lang} {run.translation_version} (NDIV {run.pot_version})"
    body_path = None
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8", delete=False) as fh:
            fh.write(body)
            body_path = fh.name
        listed = runner(["gh", "pr", "list", "--head", branch, "--state", "open", "--json", "number,url"], repo)
        existing = json.loads(listed.stdout or "[]")
        if existing:
            ref = str(existing[0]["number"])
            url = existing[0].get("url") or ""
            runner(["gh", "pr", "edit", ref, "--title", title, "--body-file", body_path], repo)
            if not draft:
                # A re-run that fixed a previously failed/partial branch turns the draft PR ready.
                runner(["gh", "pr", "ready", ref], repo, check=False)
        else:
            cmd = ["gh", "pr", "create", "--base", base, "--head", branch, "--title", title, "--body-file", body_path]
            if draft:
                cmd.append("--draft")
            created = runner(cmd, repo)
            url = (created.stdout or "").strip().splitlines()[-1] if (created.stdout or "").strip() else ""
            ref = url
        labels = ["localisation", f"lang:{run.lang}"]
        for label in labels:
            runner(["gh", "label", "create", label, "--force", "--color", "1d76db"], repo, check=False)
        if ref:
            runner(["gh", "pr", "edit", ref, "--add-label", ",".join(labels)], repo, check=False)
    finally:
        if body_path:
            Path(body_path).unlink(missing_ok=True)
    return PublishResult(branch=branch, url=url or None, draft=draft)
