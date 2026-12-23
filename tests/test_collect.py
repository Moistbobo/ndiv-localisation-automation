"""The collect step against a real git remote; only the GitHub CLI is faked."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from runner.cli import main
from runner.collect import collect, load_runs, parse_sections
from runner.models import LanguageRun
from runner.publish import _run as run_command
from runner.publish import publish_run, unmerged_work
from runner.report import write_reports

VERSION = "0.7.11"
COMBINED = f"loc/combined/{VERSION}"


class GitHub:
    """Runs git for real and keeps pull requests in memory."""

    def __init__(self, remote: Path):
        self.remote = remote
        self.prs: list[dict] = []

    def tip(self, branch):
        out = git(self.remote, "for-each-ref", "--format=%(objectname)", f"refs/heads/{branch}")
        return out.strip() or None

    def __call__(self, cmd, cwd, check=True):
        if cmd[0] != "gh":
            return run_command(cmd, cwd, check)
        out = ""
        args = {k: v for k, v in zip(cmd, cmd[1:]) if k.startswith("--")}
        if cmd[1:3] == ["pr", "list"]:
            wanted = [p for p in self.prs if p["head"] == args["--head"]
                      and (args["--state"] == "all" or p["state"] == "OPEN")]
            for p in wanted:
                if p["state"] == "OPEN":
                    p["headRefOid"] = self.tip(p["head"])
            out = json.dumps(wanted)
        elif cmd[1:3] == ["pr", "create"]:
            number = len(self.prs) + 1
            self.prs.append({"number": number, "url": f"https://x/pull/{number}", "head": args["--head"],
                             "title": args["--title"], "body": Path(args["--body-file"]).read_text(encoding="utf-8"),
                             "state": "OPEN", "draft": "--draft" in cmd})
            out = f"https://x/pull/{number}\n"
        elif cmd[1:3] == ["pr", "edit"] and "--title" in cmd:
            pr = self.prs[int(cmd[3]) - 1]
            pr.update(title=args["--title"], body=Path(args["--body-file"]).read_text(encoding="utf-8"))
        elif cmd[1:3] == ["pr", "close"]:
            self.close(self.prs[int(cmd[3]) - 1], "CLOSED")
        return subprocess.CompletedProcess(cmd, 0, out, "")

    def close(self, pr, state):
        pr.update(state=state, headRefOid=self.tip(pr["head"]))


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8").stdout


class World:
    def __init__(self, tmp: Path):
        self.tmp, self.remote, self.dev = tmp, tmp / "remote.git", tmp / "dev"
        git(tmp, "init", "-q", "--bare", "-b", "main", str(self.remote))
        git(tmp, "clone", "-q", str(self.remote), str(self.dev))
        for lang in ("es", "ja", "ru"):
            self.write(self.dev, lang, "out/{lang}.po", "old\n")
            self.write(self.dev, lang, "work/glossary.md", "terms\n")
        self.push_main()
        self.gh = GitHub(self.remote)
        self.count = 0

    @staticmethod
    def path(lang, name):
        return f"translations/ndiv_translation_{lang}/{name.format(lang=lang)}"

    def write(self, repo, lang, name, text):
        path = Path(repo) / self.path(lang, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    def push_main(self):
        git(self.dev, "add", "-A")
        git(self.dev, "commit", "-q", "-m", "main")
        git(self.dev, "push", "-q", "origin", "HEAD:main")

    def job(self, at="origin/main"):
        """A fresh checkout, as every workflow job gets."""
        self.count += 1
        repo = self.tmp / f"job{self.count}"
        git(self.tmp, "clone", "-q", str(self.remote), str(repo))
        git(repo, "checkout", "-q", "--detach", at)
        return repo

    def translate(self, reports, lang, text, status="updated", files=None, at="origin/main"):
        repo = self.job(at)
        self.write(repo, lang, "out/{lang}.po", text)
        for name, content in (files or {}).items():
            self.write(repo, lang, name, content)
        run = LanguageRun(lang=lang, language_name=lang.upper(), pot_version=VERSION, status=status,
                          translation_version="2")
        res = publish_run(repo, run, f"report {lang} {text}", runner=self.gh)
        run.commit, run.pr_url = res.commit, res.url
        write_reports(run, self.tmp / reports / f"loc-{lang}" / ".loc-auto" / "reports", f"report {lang} {text}")

    def collect(self, reports, at="origin/main"):
        return collect(self.job(at), VERSION, load_runs(self.tmp / reports, VERSION), runner=self.gh)

    def show(self, branch, lang, name="out/{lang}.po"):
        return git(self.remote, "show", f"{branch}:{self.path(lang, name)}")

    def merge_combined(self):
        """Squash-merge the open combined PR; fails on a conflict, as GitHub would refuse it."""
        git(self.dev, "fetch", "-q", "origin")
        git(self.dev, "reset", "-q", "--hard", "origin/main")
        git(self.dev, "merge", "-q", "--squash", f"origin/{COMBINED}")
        git(self.dev, "commit", "-q", "-m", "squash")
        git(self.dev, "push", "-q", "origin", "HEAD:main")
        pr = next(p for p in self.gh.prs if p["head"] == COMBINED and p["state"] == "OPEN")
        self.gh.close(pr, "MERGED")

    def unmerged(self, lang):
        work = unmerged_work(self.job(), lang, VERSION, runner=self.gh)
        return work and work.catalogue


@pytest.fixture
def world(tmp_path, monkeypatch):
    config = tmp_path / "gitconfig"
    config.write_text("[user]\nname = t\nemail = t@example.com\n[core]\nautocrlf = false\n")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    return World(tmp_path)


def test_clean_languages_share_one_pr_and_a_failed_one_keeps_its_draft(world):
    world.translate("r1", "ja", "ja new\n")
    world.translate("r1", "es", "es new\n")
    world.translate("r1", "ru", "ru broken\n", status="failed")
    res = world.collect("r1")

    assert res.languages == ["es", "ja"]
    draft, combined = world.gh.prs
    assert draft["draft"] and draft["head"] == f"loc/ru/{VERSION}" and draft["state"] == "OPEN"
    assert not combined["draft"] and combined["title"] == f"Localisation: NDIV {VERSION} (es, ja)"
    assert "report ja" in combined["body"] and "`ru`: failed, see https://x/pull/1" in combined["body"]
    assert [world.show(COMBINED, lang) for lang in ("es", "ja", "ru")] == ["es new\n", "ja new\n", "old\n"]
    assert world.gh.tip(f"loc/ja/{VERSION}") is None and world.gh.tip(f"loc/ru/{VERSION}")


def test_language_fixed_later_joins_the_open_pr_and_its_draft_closes(world):
    world.translate("r1", "ja", "ja new\n")
    world.translate("r1", "ru", "ru broken\n", status="failed")
    world.collect("r1")
    world.translate("r2", "ru", "ru new\n")
    res = world.collect("r2")

    assert res.languages == ["ja", "ru"]
    draft, combined = world.gh.prs
    assert draft["state"] == "CLOSED"
    assert set(parse_sections(combined["body"])) == {"ja", "ru"} and "Not included" not in combined["body"]
    world.merge_combined()
    assert (world.show("main", "ja"), world.show("main", "ru")) == ("ja new\n", "ru new\n")


def test_only_failed_languages_open_no_combined_pr(world):
    world.translate("r1", "ja", "x\n", status="partial")
    assert world.collect("r1") is None
    assert [p["head"] for p in world.gh.prs] == [f"loc/ja/{VERSION}"]


def test_fix_request_pushed_to_main_while_the_pr_is_open_stays_mergeable(world):
    fixes = "work/fix_requests.json"
    world.translate("r1", "ja", "ja new\n")
    world.translate("r1", "es", "es new\n")
    world.collect("r1")
    for n, (main, applied) in enumerate([("a open\n", "a applied\n"), ("a open\nb open\n", "a applied\nb applied\n")]):
        world.write(world.dev, "ja", fixes, main)
        world.write(world.dev, "es", "work/glossary.md", f"edited on main {n}\n")
        world.push_main()
        world.translate(f"fix{n}", "ja", f"ja fixed {n}\n", files={fixes: applied})
        world.collect(f"fix{n}")
    assert len(world.gh.prs) == 1
    world.merge_combined()
    assert world.show("main", "ja") == "ja fixed 1\n" and world.show("main", "ja", fixes) == "a applied\nb applied\n"
    assert world.show("main", "es") == "es new\n"
    assert world.show("main", "es", "work/glossary.md") == "edited on main 1\n"


def test_new_pr_after_the_first_one_was_merged(world):
    world.translate("r1", "ja", "ja new\n")
    world.collect("r1")
    world.merge_combined()
    world.translate("r2", "es", "es new\n")
    res = world.collect("r2")
    assert res.languages == ["es"] and res.url == "https://x/pull/2"
    world.merge_combined()
    assert (world.show("main", "ja"), world.show("main", "es")) == ("ja new\n", "es new\n")


def test_collect_can_be_repeated_and_skips_replaced_runs(world):
    world.translate("r1", "ja", "ja new\n")
    world.collect("r1")
    before = world.gh.tip(COMBINED)
    assert world.collect("r1") is None
    world.translate("r2", "es", "es one\n")
    world.translate("r3", "es", "es partial\n", status="partial")
    assert world.collect("r2") is None
    assert world.gh.tip(COMBINED) == before


def test_retry_after_the_pr_could_not_be_created(world, monkeypatch):
    world.translate("r1", "ja", "ja new\n")
    real = GitHub.__call__

    def broken(self, cmd, cwd, check=True):
        if cmd[:3] == ["gh", "pr", "create"]:
            raise RuntimeError("GitHub is down")
        return real(self, cmd, cwd, check)

    monkeypatch.setattr(GitHub, "__call__", broken)
    with pytest.raises(RuntimeError):
        world.collect("r1")
    monkeypatch.setattr(GitHub, "__call__", real)
    assert world.collect("r1").languages == ["ja"]
    assert world.show(COMBINED, "ja") == "ja new\n"


def test_unmerged_work_is_found_at_every_stage(world):
    assert world.unmerged("ja") is None
    world.translate("r1", "ja", "ja new\n")
    assert world.unmerged("ja") == "ja new\n"           # pushed, not collected yet
    world.collect("r1")
    assert world.unmerged("ja") == "ja new\n"           # in the open combined PR
    assert world.unmerged("es") is None                 # not part of that PR
    world.translate("r2", "ja", "ja newer\n", status="partial")
    assert world.unmerged("ja") == "ja newer\n"         # its own draft is newer than the combined PR
    for pr in world.gh.prs:
        world.gh.close(pr, "CLOSED")
    assert world.unmerged("ja") is None                 # branches still exist, but their PRs are finished


def test_long_reports_are_cut_to_the_github_limit(world):
    for lang in ("es", "ja", "ru"):
        world.translate("r1", lang, "- a line of the report\n" * 2500)
    world.collect("r1")
    world.translate("r2", "ja", "short\n")
    world.collect("r2")
    body = world.gh.prs[0]["body"]
    assert len(body) < 65536 and set(parse_sections(body)) == {"es", "ja", "ru"}
    assert body.count("Report cut to fit") == 2


def test_collect_cli_without_reports(world, tmp_path, capsys):
    (tmp_path / "empty").mkdir()
    assert main(["collect", "--repo", str(world.job()), "--pot-version", VERSION,
                 "--reports", str(tmp_path / "empty")]) == 0
    assert "No clean language" in capsys.readouterr().out
