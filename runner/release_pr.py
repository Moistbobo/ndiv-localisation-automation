"""Open or update the pull request that publishes a release when it is merged."""
from __future__ import annotations

import argparse
import sys
import tempfile
import time
from pathlib import Path

from .announce import TABLE_HEADER, notes_box, read_notes
from .publish import PublishError, _run, body_file, open_pr, remote_tip
from .release import available_languages, prepare_release

PR_BRANCH = "prepare-release"


def _released_versions(repo: Path, commit: str, runner) -> dict[str, str]:
    """lang -> translation version of the languages the release branch ships now."""
    with tempfile.TemporaryDirectory(prefix="loc-released-") as tmp:
        tree = Path(tmp) / "tree"
        runner(["git", "worktree", "add", "-q", "--detach", str(tree), commit], repo)
        try:
            return {ws.lang: str(ws.config.get("translation_version", "")) for ws in available_languages(tree)}
        finally:
            runner(["git", "worktree", "remove", "--force", str(tree)], repo)


def render_body(manifest: dict, released: dict[str, str], notes: str = "") -> str:
    lines = [f"Merging this PR publishes a GitHub release for NDIV {manifest['game_version']}.", "",
             notes_box(notes), "",
             f"{TABLE_HEADER} Last release | This release |", "|---|---|---|"]
    for item in manifest["languages"]:
        old, new = released.get(item["lang"]), item["translation_version"]
        lines.append(f"| {item['language_name']} (`{item['lang']}`) | {old or 'new'} | "
                     f"{new}{' (unchanged)' if old == new else ''} |")
    dropped = sorted(set(released) - {item["lang"] for item in manifest["languages"]})
    if dropped:
        lines += ["", "No longer included: " + ", ".join(f"`{lang}`" for lang in dropped) + "."]
    lines += ["", "The release files and notes were built once as a check. Run **Prepare release** again to pick up "
                  "newer changes from the source branch."]
    return "\n".join(lines) + "\n"


def prepare_release_pr(repo: Path, *, source: str = "main", target: str = "release", remote: str = "origin",
                       runner=_run) -> str | None:
    """Return the PR URL, or None if the release branch already has everything.

    The PR branch holds one merge commit with exactly the files of `source`. That cannot conflict, even when earlier
    release PRs were squashed and git no longer sees their commits on `target`.
    """
    repo = Path(repo)

    def rev(name: str) -> str:
        return runner(["git", "rev-parse", name], repo).stdout.strip()

    head, released = remote_tip(repo, source, remote, runner), remote_tip(repo, target, remote, runner)
    if not head or not released:
        raise PublishError(f"branch {source!r} or {target!r} does not exist on {remote}")
    if rev("HEAD") != head:
        raise PublishError(f"check out the latest {source!r} first")
    if rev(f"{head}^{{tree}}") == rev(f"{released}^{{tree}}"):
        return None
    if rev(f"{released}^{{tree}}") not in runner(["git", "log", "--format=%T", head], repo).stdout.split():
        raise PublishError(f"{target!r} has changes that were never on {source!r}; merge them into {source!r} first")

    with tempfile.TemporaryDirectory(prefix="loc-release-") as tmp:
        manifest = prepare_release(repo, tag=str(int(time.time())), out_dir=Path(tmp))
    title = f"release: NDIV {manifest['game_version']} translations"
    versions = _released_versions(repo, released, runner)

    commit = runner(["git", "commit-tree", f"{head}^{{tree}}", "-p", released, "-p", head, "-m", title],
                    repo).stdout.strip()
    old = remote_tip(repo, PR_BRANCH, remote, runner) or ""
    runner(["git", "push", f"--force-with-lease=refs/heads/{PR_BRANCH}:{old}", remote,
            f"{commit}:refs/heads/{PR_BRANCH}"], repo)
    pr = open_pr(repo, PR_BRANCH, runner)
    notes = (read_notes(pr.get("body")) or "") if pr else ""    # keep what was typed
    with body_file(render_body(manifest, versions, notes)) as path:
        if pr:
            runner(["gh", "pr", "edit", str(pr["number"]), "--title", title, "--body-file", path], repo)
            return pr["url"]
        created = runner(["gh", "pr", "create", "--base", target, "--head", PR_BRANCH, "--title", title,
                          "--body-file", path], repo)
        return created.stdout.strip().splitlines()[-1]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m runner.release_pr", description=__doc__)
    parser.add_argument("--repo", default=".", help="checkout of the source branch with full history")
    parser.add_argument("--source", default="main")
    parser.add_argument("--target", default="release")
    args = parser.parse_args(argv)
    try:
        url = prepare_release_pr(Path(args.repo).resolve(), source=args.source, target=args.target)
    except (PublishError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"Release PR: {url}" if url else f"Nothing to release: {args.target} already matches {args.source}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
