"""Push a finished language run to its branch. Clean runs are collected into one PR (collect.py); others get a draft PR."""
from __future__ import annotations

import json
import subprocess
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from .models import LanguageRun
from .workspace import WORKSPACES_DIR, WORKSPACE_PREFIX


class PublishError(RuntimeError):
    pass


@dataclass
class PublishResult:
    branch: str
    commit: str
    url: str | None = None
    draft: bool = False


def language_branch(lang: str, pot_version: str) -> str:
    return f"loc/{lang}/{pot_version}"


def combined_branch(pot_version: str) -> str:
    return f"loc/combined/{pot_version}"


def workspace_path(lang: str) -> str:
    return f"{WORKSPACES_DIR}/{WORKSPACE_PREFIX}{lang}"


@dataclass
class Resume:
    """Work of this version that is committed on a branch but not merged."""
    catalogue: str
    fix_requests: list[dict]


def _run(cmd: list[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()[:500]
        raise PublishError(f"{' '.join(cmd[:4])} failed ({proc.returncode}): {detail}")
    return proc


def remote_tip(repo: Path, branch: str, remote: str = "origin", runner=_run) -> str | None:
    """Commit at the tip of a remote branch, fetched so that it can be read, or None if there is no such branch."""
    listed = runner(["git", "ls-remote", "--heads", remote, f"refs/heads/{branch}"], repo).stdout.split()
    if not listed:
        return None
    runner(["git", "fetch", "-q", remote, listed[0]], repo)
    return listed[0]


def open_pr(repo: Path, branch: str, runner=_run) -> dict | None:
    listed = runner(["gh", "pr", "list", "--head", branch, "--state", "open", "--json", "number,url,body"], repo)
    prs = json.loads(listed.stdout or "[]")
    return prs[0] if prs else None


def unmerged_work(repo: Path, lang: str, pot_version: str, *, remote: str = "origin", runner=_run) -> Resume | None:
    """Catalogue and fix requests of this version that are not on the base branch yet, else None.

    The language branch comes first: it is deleted once collected, so it is newer than the combined PR. Branches of
    merged and closed PRs are ignored, because they may hold older text than the base branch.
    """
    branch = language_branch(lang, pot_version)
    tip = remote_tip(repo, branch, remote, runner)
    if tip:
        listed = runner(["gh", "pr", "list", "--head", branch, "--state", "all", "--limit", "100",
                         "--json", "state,headRefOid"], repo)
        finished = {pr["headRefOid"] for pr in json.loads(listed.stdout or "[]") if pr["state"] != "OPEN"}
        if tip not in finished:
            return _read_work(repo, tip, lang, runner)
    branch = combined_branch(pot_version)
    tip = remote_tip(repo, branch, remote, runner) if open_pr(repo, branch, runner) else None
    if tip:
        changed = runner(["git", "diff", "--quiet", f"HEAD...{tip}", "--", workspace_path(lang)], repo, check=False)
        if changed.returncode == 1:
            return _read_work(repo, tip, lang, runner)
    return None


def _read_work(repo: Path, commit: str, lang: str, runner) -> Resume | None:
    ws_rel = workspace_path(lang)
    catalogue = runner(["git", "show", f"{commit}:{ws_rel}/out/{lang}.po"], repo, check=False)
    if catalogue.returncode != 0:
        return None
    fixes = runner(["git", "show", f"{commit}:{ws_rel}/work/fix_requests.json"], repo, check=False)
    data = json.loads(fixes.stdout) if fixes.returncode == 0 else {}
    return Resume(catalogue.stdout, data.get("requests", []) if isinstance(data, dict) else data)


@contextmanager
def body_file(body: str):
    with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8", delete=False) as fh:
        fh.write(body)
    try:
        yield fh.name
    finally:
        Path(fh.name).unlink(missing_ok=True)


def add_labels(repo: Path, ref: str, labels: list[str], runner=_run) -> None:
    """Best effort: a missing label must not fail the run."""
    for label in labels:
        runner(["gh", "label", "create", label, "--force", "--color", "1d76db"], repo, check=False)
    runner(["gh", "pr", "edit", ref, "--add-label", ",".join(labels)], repo, check=False)


def publish_run(
    repo: Path,
    run: LanguageRun,
    body: str,
    *,
    base: str = "main",
    remote: str = "origin",
    runner=_run,
) -> PublishResult:
    """Commit the workspace changes to loc/<lang>/<game-version>.

    A run whose status is not "updated" also gets a draft PR carrying the report.
    """
    repo = Path(repo)
    branch = language_branch(run.lang, run.pot_version)
    ws_rel = workspace_path(run.lang)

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

    commit = runner(["git", "rev-parse", "HEAD"], repo).stdout.strip()
    if run.status == "updated":
        return PublishResult(branch=branch, commit=commit)      # `collect` puts it in the combined PR

    title = f"Localisation {run.lang} {run.translation_version} (NDIV {run.pot_version})"
    with body_file(body) as path:
        existing = open_pr(repo, branch, runner)
        if existing:
            url = existing["url"]
            runner(["gh", "pr", "edit", str(existing["number"]), "--title", title, "--body-file", path], repo)
        else:
            created = runner(["gh", "pr", "create", "--base", base, "--head", branch, "--title", title,
                              "--body-file", path, "--draft"], repo)
            url = created.stdout.strip().splitlines()[-1]
    add_labels(repo, url, ["localisation", f"lang:{run.lang}"], runner)
    return PublishResult(branch=branch, commit=commit, url=url, draft=True)
