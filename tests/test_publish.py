from __future__ import annotations

from pathlib import Path

import pytest

from runner.models import LanguageRun
from runner.publish import PublishError, publish_run


class FakeRunner:
    """Stands in for subprocess in publish_run: records commands and canned replies."""

    def __init__(self, *, pr_list="[]", diff_rc=1, create_url="https://github.com/o/r/pull/5"):
        self.cmds: list[list[str]] = []
        self.pr_list = pr_list
        self.diff_rc = diff_rc
        self.create_url = create_url
        self.bodies: list[str] = []

    def __call__(self, cmd, cwd, check=True):
        self.cmds.append(list(cmd))
        if "--body-file" in cmd:
            self.bodies.append(Path(cmd[cmd.index("--body-file") + 1]).read_text(encoding="utf-8"))
        stdout = ""
        if cmd[:3] == ["git", "diff", "--cached"]:
            return _proc(cmd, self.diff_rc)
        if cmd[:3] == ["gh", "pr", "list"]:
            stdout = self.pr_list
        elif cmd[:3] == ["gh", "pr", "create"]:
            stdout = self.create_url + "\n"
        return _proc(cmd, 0, stdout)


class _Proc:
    def __init__(self, rc, out):
        self.returncode = rc
        self.stdout = out
        self.stderr = ""


def _proc(cmd, rc, stdout=""):
    return _Proc(rc, stdout)


def _run(status="updated", lang="zh_CN"):
    return LanguageRun(lang=lang, language_name="Simplified Chinese", pot_version="0.7.7",
                       translation_version="2", status=status)


def test_updated_run_pushes_its_branch_without_a_pr(repo):
    runner = FakeRunner()
    res = publish_run(repo, _run(), "## body\n", base="main", runner=runner)
    cmds = runner.cmds
    assert (res.branch, res.url, res.draft) == ("loc/zh_CN/0.7.7", None, False)
    assert ["git", "add", "-A", "--", "translations/ndiv_translation_zh_CN"] in cmds
    commit = next(c for c in cmds if c[:3] == ["git", "commit", "-m"])
    assert "NDIV 0.7.7" in commit[3] and "-> 2" in commit[3]
    assert ["git", "push", "--force-with-lease", "-u", "origin", "loc/zh_CN/0.7.7"] in cmds
    assert not any(c[0] == "gh" for c in cmds)


@pytest.mark.parametrize("status", ["partial", "failed"])
def test_non_updated_run_creates_draft_pr(repo, status):
    runner = FakeRunner()
    res = publish_run(repo, _run(status=status), "## body\n", runner=runner)
    assert res.draft is True
    create = next(c for c in runner.cmds if c[:3] == ["gh", "pr", "create"])
    assert "--draft" in create
    assert create[create.index("--base") + 1] == "main"
    assert create[create.index("--head") + 1] == "loc/zh_CN/0.7.7"
    assert create[create.index("--title") + 1] == "Localisation zh_CN 2 (NDIV 0.7.7)"
    assert runner.bodies == ["## body\n"]
    assert any(c[:4] == ["gh", "pr", "edit", res.url] and "--add-label" in c for c in runner.cmds)


def test_existing_draft_pr_is_updated_not_recreated(repo):
    runner = FakeRunner(pr_list='[{"number": 7, "url": "https://github.com/o/r/pull/7", "body": ""}]')
    res = publish_run(repo, _run(status="partial"), "## new body\n", runner=runner)
    assert res.url == "https://github.com/o/r/pull/7" and res.draft is True
    assert not any(c[:3] == ["gh", "pr", "create"] for c in runner.cmds)
    edit = next(c for c in runner.cmds if c[:3] == ["gh", "pr", "edit"] and "--title" in c)
    assert edit[3] == "7"
    assert runner.bodies == ["## new body\n"]


def test_nothing_to_publish_raises(repo):
    runner = FakeRunner(diff_rc=0)
    with pytest.raises(PublishError, match="nothing to publish"):
        publish_run(repo, _run(), "body", runner=runner)
    assert not any(c[:2] == ["git", "push"] for c in runner.cmds)
