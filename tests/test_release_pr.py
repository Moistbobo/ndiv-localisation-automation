"""The release PR against a real git remote; only the GitHub CLI is faked."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from runner.announce import read_notes
from runner.publish import PublishError
from runner.publish import _run as run_command
from runner.release_pr import PR_BRANCH, prepare_release_pr


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8").stdout


class World:
    def __init__(self, tmp: Path):
        self.remote, self.dev, self.prs = tmp / "remote.git", tmp / "dev", []
        git(tmp, "init", "-q", "--bare", "-b", "main", str(self.remote))
        git(tmp, "clone", "-q", str(self.remote), str(self.dev))
        (self.dev / "pot").mkdir()
        (self.dev / "pot" / "ndiv-0.7.7.pot").write_text("", encoding="utf-8")
        self.language("ja", "1")
        self.language("la", "4")
        self.commit("main")
        git(self.dev, "push", "-q", "origin", "HEAD:release")

    def language(self, lang, version, enabled=True, notes=True):
        ws = self.dev / "translations" / f"ndiv_translation_{lang}"
        for folder in (ws / "work", ws / "out", self.dev / ".github" / "release_notes"):
            folder.mkdir(parents=True, exist_ok=True)
        (ws / "work" / "config.json").write_text(json.dumps({
            "lang": lang, "language_name": lang.upper(), "output": f"out/{lang}.po", "enabled": enabled,
            "install_filename": "x_{version}.po", "translation_version": version}), encoding="utf-8")
        (ws / "out" / f"{lang}.po").write_text(f'msgid "Hello"\nmsgstr "v{version}"\n', encoding="utf-8")
        if notes:
            (self.dev / ".github" / "release_notes" / f"{lang}.md").write_text("notes", encoding="utf-8")

    def commit(self, branch):
        git(self.dev, "add", "-A")
        git(self.dev, "commit", "-q", "-m", "change")
        git(self.dev, "push", "-q", "origin", f"HEAD:{branch}")

    def __call__(self, cmd, cwd, check=True):
        if cmd[0] != "gh":
            return run_command(cmd, cwd, check)
        out = ""
        if cmd[2] == "list":
            out = json.dumps(self.prs)
        else:
            body = Path(cmd[cmd.index("--body-file") + 1]).read_text(encoding="utf-8")
            if cmd[2] == "create":
                assert cmd[cmd.index("--base") + 1] == "release"
                self.prs.append({"number": 1, "url": "https://x/pull/1"})
                out = "https://x/pull/1\n"
            self.prs[0].update(title=cmd[cmd.index("--title") + 1], body=body)
        return subprocess.CompletedProcess(cmd, 0, out, "")

    def prepare(self):
        return prepare_release_pr(self.dev, runner=self)

    def squash_merge(self):
        """Merge the PR as GitHub's squash button does; git fails here on a conflict."""
        git(self.dev, "fetch", "-q", "origin")
        git(self.dev, "checkout", "-q", "--detach", "origin/release")
        git(self.dev, "merge", "-q", "--squash", f"origin/{PR_BRANCH}")
        git(self.dev, "commit", "-q", "-m", "release")
        git(self.dev, "push", "-q", "origin", "HEAD:release")
        git(self.dev, "checkout", "-q", "--detach", "origin/main")
        self.prs.clear()

    def tree(self, branch):
        return git(self.remote, "rev-parse", f"{branch}^{{tree}}")


@pytest.fixture
def world(tmp_path, monkeypatch):
    config = tmp_path / "gitconfig"
    config.write_text("[user]\nname = t\nemail = t@example.com\n[core]\nautocrlf = false\n")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    return World(tmp_path)


def test_every_release_merges_cleanly_even_after_squash_merges(world):
    for version in ("2", "3", "4"):
        world.language("ja", version)
        world.commit("main")
        assert world.prepare() == "https://x/pull/1"
        world.squash_merge()
        assert world.tree("release") == world.tree("main")


def test_body_lists_changes_since_the_last_release(world):
    world.language("ja", "2")
    world.language("la", "4", enabled=False)
    world.language("es", "1")
    world.commit("main")
    world.prepare()
    pr = world.prs[0]
    assert pr["title"] == "release: NDIV 0.7.7 translations"
    assert "| JA (`ja`) | 1 | 2 |" in pr["body"] and "| ES (`es`) | new | 1 |" in pr["body"]
    assert "No longer included: `la`." in pr["body"]


def test_second_run_updates_the_open_pr(world):
    world.language("ja", "2")
    world.commit("main")
    world.prepare()
    world.language("ja", "3")
    world.commit("main")
    world.prepare()
    assert len(world.prs) == 1 and "| 1 | 3 |" in world.prs[0]["body"]
    assert world.tree(PR_BRANCH) == world.tree("main")


def test_nothing_to_release(world):
    assert world.prepare() is None and not world.prs


def test_stops_when_release_has_its_own_changes(world):
    git(world.dev, "checkout", "-q", "--detach", "origin/release")
    world.language("ja", "9")
    world.commit("release")
    git(world.dev, "checkout", "-q", "--detach", "origin/main")
    world.language("la", "5")
    world.commit("main")
    with pytest.raises(PublishError, match="never on 'main'"):
        world.prepare()
    assert not world.prs


def test_stops_when_the_release_cannot_be_built(world):
    world.language("es", "1", notes=False)
    world.commit("main")
    with pytest.raises(ValueError, match="es.md"):
        world.prepare()
    assert not world.prs


def test_second_run_keeps_the_typed_notes(world):
    world.language("ja", "2")
    world.commit("main")
    world.prepare()
    world.prs[0]["body"] = world.prs[0]["body"].replace("notes:start -->\n", "notes:start -->\nFixed a typo.")
    world.language("ja", "3")
    world.commit("main")
    world.prepare()
    assert read_notes(world.prs[0]["body"]) == "Fixed a typo." and "| 1 | 3 |" in world.prs[0]["body"]
