from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest

from runner.models import LanguageRun
from runner.publish import PublishError, branch_name, open_pr_work, publish_run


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


def test_branch_name():
    assert branch_name(_run()) == "loc/zh_CN/0.7.7"


def test_updated_run_creates_non_draft_pr(repo):
    runner = FakeRunner()
    res = publish_run(repo, _run(), "## body\n", base="main", runner=runner)
    cmds = runner.cmds
    assert res == type(res)(branch="loc/zh_CN/0.7.7", url="https://github.com/o/r/pull/5", draft=False)

    assert cmds[0] == ["git", "fetch", "origin", "loc/zh_CN/0.7.7:refs/remotes/origin/loc/zh_CN/0.7.7"]
    assert cmds[1] == ["git", "checkout", "-B", "loc/zh_CN/0.7.7"]
    assert cmds[2] == ["git", "add", "-A", "--", "translations/ndiv_translation_zh_CN"]
    commit = next(c for c in cmds if c[:3] == ["git", "commit", "-m"])
    assert "NDIV 0.7.7" in commit[3] and "-> 2" in commit[3]
    assert ["git", "push", "--force-with-lease", "-u", "origin", "loc/zh_CN/0.7.7"] in cmds

    create = next(c for c in cmds if c[:3] == ["gh", "pr", "create"])
    assert "--draft" not in create
    assert create[create.index("--base") + 1] == "main"
    assert create[create.index("--head") + 1] == "loc/zh_CN/0.7.7"
    assert create[create.index("--title") + 1] == "Localisation zh_CN 2 (NDIV 0.7.7)"
    assert runner.bodies == ["## body\n"]
    assert any(c[:4] == ["gh", "pr", "edit", "https://github.com/o/r/pull/5"] and "--add-label" in c for c in cmds)


@pytest.mark.parametrize("status", ["partial", "failed"])
def test_non_updated_run_creates_draft_pr(repo, status):
    runner = FakeRunner()
    res = publish_run(repo, _run(status=status), "## body\n", runner=runner)
    assert res.draft is True
    create = next(c for c in runner.cmds if c[:3] == ["gh", "pr", "create"])
    assert "--draft" in create


def test_existing_pr_is_updated_not_recreated(repo):
    runner = FakeRunner(pr_list='[{"number": 7, "url": "https://github.com/o/r/pull/7"}]')
    res = publish_run(repo, _run(), "## new body\n", runner=runner)
    assert res.url == "https://github.com/o/r/pull/7" and res.draft is False
    assert not any(c[:3] == ["gh", "pr", "create"] for c in runner.cmds)
    edit = next(c for c in runner.cmds if c[:3] == ["gh", "pr", "edit"] and "--title" in c)
    assert edit[3] == "7"
    assert ["gh", "pr", "ready", "7"] in runner.cmds
    assert runner.bodies == ["## new body\n"]
    # labels are added to the same PR; label creation is best effort
    assert any(c[:3] == ["gh", "pr", "edit"] and "--add-label" in c and c[3] == "7" for c in runner.cmds)


def test_nothing_to_publish_raises(repo):
    runner = FakeRunner(diff_rc=0)
    with pytest.raises(PublishError, match="nothing to publish"):
        publish_run(repo, _run(), "body", runner=runner)
    assert not any(c[:2] == ["git", "push"] for c in runner.cmds)


def test_open_pr_work_reads_only_open_prs(tmp_path):
    class Git(FakeRunner):
        def __call__(self, cmd, cwd, check=True):
            if cmd[:2] == ["git", "show"]:
                self.cmds.append(list(cmd))
                if cmd[2].endswith("out/ja.po"):
                    return _proc(cmd, 0, "catalogue")
                return _proc(cmd, 128)
            return super().__call__(cmd, cwd, check)

    merged = Git(pr_list="[]")
    assert open_pr_work(tmp_path, "ja", "0.7.10", runner=merged) is None
    assert not any(c[0] == "git" for c in merged.cmds)
    opened = Git(pr_list='[{"number": 7}]')
    work = open_pr_work(tmp_path, "ja", "0.7.10", runner=opened)
    assert (work.catalogue, work.fix_requests) == ("catalogue", [])
    assert "loc/ja/0.7.10" in opened.cmds[0] and "open" in opened.cmds[0]
