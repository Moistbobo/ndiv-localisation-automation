"""Collect the clean language branches of a game version into one pull request.

Each language run pushes one commit to loc/<lang>/<version>. This step copies the files of every clean run onto
loc/combined/<version>, opens or updates its PR and then deletes the language branch. Partial and failed runs keep
their own draft PR until a re-run is clean.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from .publish import (
    _run, add_labels, body_file, combined_branch, language_branch, open_pr, remote_tip, workspace_path,
)

BODY_LIMIT = 60000      # GitHub rejects PR bodies over 65536 characters
CUT_NOTE = "\n\n_Report cut to fit. The full report is in the artifacts of the workflow run._"
SECTION_RE = re.compile(
    r"<!-- loc:(?P<lang>\w+) -->\n<details><summary>(?P<summary>.*?)</summary>\n\n(?P<report>.*?)\n\n</details>\n"
    r"<!-- /loc:(?P=lang) -->", re.S)


@dataclass
class FinishedRun:
    lang: str
    status: str
    commit: str
    pr_url: str
    summary: str
    report: str


@dataclass
class CollectResult:
    branch: str
    url: str
    languages: list[str]        # every language in the PR, including those of earlier runs


def load_runs(reports: Path, pot_version: str) -> list[FinishedRun]:
    """Read the reports of this workflow run (<artifact>/.loc-auto/reports/<lang>.json and .md)."""
    runs = []
    for path in sorted(Path(reports).rglob("reports/*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data["pot_version"] != pot_version:
            continue
        summary = (f"{data['language_name']} ({data['lang']}), version {data['translation_version']}: "
                   f"{len(data['fallbacks'])} fell back to English")
        runs.append(FinishedRun(data["lang"], data["status"], data.get("commit") or "", data.get("pr_url") or "",
                                summary, path.with_suffix(".md").read_text(encoding="utf-8").strip()))
    return runs


def parse_sections(body: str) -> dict[str, tuple[str, str]]:
    return {m["lang"]: (m["summary"], m["report"]) for m in SECTION_RE.finditer(body.replace("\r\n", "\n"))}


def render_body(sections: dict[str, tuple[str, str]], held: list[FinishedRun]) -> str:
    head = ["Merging this PR takes every language listed below.", ""]
    if held:
        head += ["Not included, because the latest run was not clean:", ""]
        head += [f"- `{r.lang}`: {r.status}" + (f", see {r.pr_url}" if r.pr_url else "") for r in held] + [""]
    budget = BODY_LIMIT // max(1, len(sections)) - 400
    parts = ["\n".join(head)]
    for lang, (summary, report) in sorted(sections.items()):
        if len(report) > budget:
            report = report[:budget].rsplit("\n", 1)[0].removesuffix(CUT_NOTE) + CUT_NOTE
        parts.append(f"<!-- loc:{lang} -->\n<details><summary>{summary}</summary>\n\n{report}\n\n</details>\n"
                     f"<!-- /loc:{lang} -->")
    return "\n\n".join(parts) + "\n"


def _changes(repo: Path, run: FinishedRun, runner) -> dict[str, str]:
    """path -> git status letter for what the language commit changed in its workspace."""
    out = runner(["git", "diff", "--name-status", "--no-renames", "-z", f"{run.commit}^", run.commit, "--",
                  workspace_path(run.lang)], repo).stdout
    fields = out.split("\0")
    return dict(zip(fields[1::2], fields[::2]))


def _take(repo: Path, commit: str, changes: dict[str, str], runner) -> None:
    for path, status in changes.items():
        if status == "D":
            runner(["git", "rm", "-q", "--ignore-unmatch", "--", path], repo)
        else:
            runner(["git", "checkout", commit, "--", path], repo)


def _merge_base_branch(repo: Path, start: str, changes: dict[str, tuple[str, str]], runner, logger) -> None:
    """Bring the open combined branch up to the commit the languages were translated from.

    Conflicts in files that a clean run replaces anyway take that run's version. Any other conflict is left for the
    PR, where a person can see it.
    """
    if runner(["git", "merge-base", "--is-ancestor", start, "HEAD"], repo, check=False).returncode == 0:
        return
    merged = runner(["git", "merge", "--no-ff", "--no-commit", start], repo, check=False)
    if merged.returncode != 0:
        unmerged = runner(["git", "diff", "--name-only", "--diff-filter=U", "-z"], repo).stdout.split("\0")[:-1]
        if not unmerged or not set(unmerged) <= set(changes):
            runner(["git", "merge", "--abort"], repo, check=False)
            logger(f"collect: the base branch conflicts with the open PR in {', '.join(unmerged) or 'unknown files'}")
            return
        for path in unmerged:
            commit, status = changes[path]
            _take(repo, commit, {path: status}, runner)
    runner(["git", "commit", "-m", "Merge the base branch"], repo)


def collect(repo: Path, pot_version: str, runs: list[FinishedRun], *, base: str = "main", remote: str = "origin",
            runner=_run, logger=print) -> CollectResult | None:
    repo = Path(repo)
    ready = []
    for run in runs:
        if run.status != "updated":
            continue
        if run.commit and remote_tip(repo, language_branch(run.lang, pot_version), remote, runner) == run.commit:
            ready.append(run)
        else:
            logger(f"collect: {run.lang} skipped, its branch was already collected or replaced by a newer run")
    if not ready:
        logger("collect: no clean language to collect")
        return None

    branch = combined_branch(pot_version)
    start = runner(["git", "rev-parse", "HEAD"], repo).stdout.strip()
    pr = open_pr(repo, branch, runner)
    tip = remote_tip(repo, branch, remote, runner)
    changes = {run.lang: _changes(repo, run, runner) for run in ready}
    runner(["git", "checkout", "-q", "-B", branch, tip if pr and tip else start], repo)
    if pr and tip:
        by_path = {path: (run.commit, status) for run in ready for path, status in changes[run.lang].items()}
        _merge_base_branch(repo, start, by_path, runner, logger)
    for run in ready:
        _take(repo, run.commit, changes[run.lang], runner)
        if runner(["git", "diff", "--cached", "--quiet"], repo, check=False).returncode != 0:
            message = runner(["git", "log", "-1", "--format=%s", run.commit], repo).stdout.strip()
            runner(["git", "commit", "-m", message], repo)
    # The lease rejects the push if anything else moved the branch since it was read above.
    runner(["git", "push", f"--force-with-lease=refs/heads/{branch}:{tip or ''}", remote,
            f"HEAD:refs/heads/{branch}"], repo)

    sections = parse_sections(pr["body"]) if pr else {}
    sections.update({run.lang: (run.summary, run.report) for run in ready})
    languages = sorted(sections)
    title = f"Localisation: NDIV {pot_version} ({', '.join(languages)})"
    held = [run for run in runs if run.status in ("partial", "failed")]
    with body_file(render_body(sections, held)) as path:
        if pr:
            runner(["gh", "pr", "edit", str(pr["number"]), "--title", title, "--body-file", path], repo)
            url = pr["url"]
        else:
            created = runner(["gh", "pr", "create", "--base", base, "--head", branch, "--title", title,
                              "--body-file", path], repo)
            url = created.stdout.strip().splitlines()[-1]
    add_labels(repo, url, ["localisation", *(f"lang:{lang}" for lang in languages)], runner)

    for run in ready:
        _retire(repo, run, language_branch(run.lang, pot_version), url, remote, runner)
    return CollectResult(branch, url, languages)


def _retire(repo: Path, run: FinishedRun, branch: str, url: str, remote: str, runner) -> None:
    """Close the language's own draft PR, if any, and delete its branch."""
    if remote_tip(repo, branch, remote, runner) != run.commit:
        return      # a newer run pushed meanwhile; its own collect step handles the branch
    draft = open_pr(repo, branch, runner)
    if draft:
        runner(["gh", "pr", "close", str(draft["number"]), "--comment", f"Included in {url}"], repo)
    runner(["git", "push", f"--force-with-lease=refs/heads/{branch}:{run.commit}", remote, f":refs/heads/{branch}"],
           repo)
