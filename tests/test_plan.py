from __future__ import annotations

import json

import pytest

from runner.plan import github_matrix, plan_all
from runner.providers import FakeProvider
from runner.translate import run_language
from runner.workspace import discover_languages, pending_units

from conftest import make_repo


def test_plan_first_run_counts_pending_without_mutating(repo, pot_v1):
    ws_root = repo / "translations" / "ndiv_translation_zh_CN"
    before = (ws_root / "data" / "source.pot").read_bytes()
    plans = plan_all(repo, pot_v1)
    assert len(plans) == 1
    p = plans[0]
    assert (p.lang, p.language_name) == ("zh_CN", "Simplified Chinese")
    assert p.pending == 24
    assert p.player_total == 24
    assert p.translated == 0
    assert p.is_new is True and p.allow_new is False
    # the real workspace is untouched by planning
    assert not (ws_root / "work" / "units.json").exists()
    assert not (ws_root / "out" / "zh_CN.po").exists()
    assert (ws_root / "data" / "source.pot").read_bytes() == before


def test_plan_after_full_run_is_zero_then_v2_shows_only_new_work(repo, pot_v1, pot_v2):
    run_language(repo, "zh_CN", pot_v1, "0.7.6", FakeProvider(), logger=lambda *_: None)
    assert plan_all(repo, pot_v1)[0].pending == 0
    p2 = plan_all(repo, pot_v2)[0]
    # Settings->Settings Menu (changed), Resume removed, Confirm + Cancel added
    assert p2.pending == 3
    assert p2.translated == 22
    assert p2.is_new is False
    # an existing language's updates run automatically, no manual start needed
    assert github_matrix([p2]) == {"include": [{"lang": "zh_CN", "language_name": "Simplified Chinese", "pending": 3}]}


def test_new_language_requires_manual_start(repo, pot_v1):
    plans = plan_all(repo, pot_v1)
    assert plans[0].is_new is True
    # a brand-new language is never scheduled automatically, even though enabled defaults to true
    assert github_matrix(plans) == {"include": []}
    # naming it in a manual dispatch (languages + allow_new) starts it
    explicit = plan_all(repo, pot_v1, ["zh_CN"], allow_new=True)
    assert explicit[0].allow_new is True
    assert github_matrix(explicit) == {"include": [{"lang": "zh_CN", "language_name": "Simplified Chinese", "pending": 24}]}
    # allow_new without an explicit selection still leaves new languages out
    assert github_matrix(plan_all(repo, pot_v1, None, allow_new=True)) == {"include": []}


def test_github_matrix_skips_existing_language_without_work(repo, pot_v1):
    run_language(repo, "zh_CN", pot_v1, "0.7.6", FakeProvider(), logger=lambda *_: None)
    assert github_matrix(plan_all(repo, pot_v1)) == {"include": []}


def test_plan_unknown_language_and_missing_pot(repo, pot_v1):
    with pytest.raises(ValueError, match="unknown language"):
        plan_all(repo, pot_v1, ["xx"])
    with pytest.raises(FileNotFoundError):
        plan_all(repo, repo / "pot" / "nope.pot")


def test_plan_includes_language_with_only_validation_errors(repo, pot_v1):
    from runner.workspace import load_workspace

    run_language(repo, "zh_CN", pot_v1, "0.7.6", FakeProvider(), logger=lambda *_: None)
    ws = load_workspace(repo, "zh_CN")
    units = ws.units
    for u in units:
        if u["msgid"] == "Destroy %s targets":
            u["msgstr"] = "【译文】Destroy targets"
    (ws.work / "units.json").write_text(__import__("json").dumps(units, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    p = plan_all(repo, pot_v1)[0]
    assert (p.pending, p.validation_errors) == (0, 1)
    assert github_matrix([p]) == {"include": [{"lang": "zh_CN", "language_name": "Simplified Chinese", "pending": 0}]}


def test_plan_skips_disabled_language_in_matrix(repo, pot_v1, pot_v2):
    from runner.workspace import load_workspace

    run_language(repo, "zh_CN", pot_v1, "0.7.6", FakeProvider(), logger=lambda *_: None)
    ws = load_workspace(repo, "zh_CN")
    cfg = ws.config
    cfg["enabled"] = False
    ws.save_config(cfg)
    plans = plan_all(repo, pot_v2)
    assert plans[0].enabled is False and plans[0].pending == 3 and plans[0].is_new is False
    assert github_matrix(plans) == {"include": []}
    # an existing language without the flag stays enabled (default true)
    cfg.pop("enabled")
    ws.save_config(cfg)
    assert plan_all(repo, pot_v2)[0].enabled is True
    assert github_matrix(plan_all(repo, pot_v2))["include"][0]["lang"] == "zh_CN"


def test_plan_schedules_existing_language_with_open_fix_requests(repo, pot_v1):
    from runner.plan import render_plan
    from runner.workspace import load_workspace

    run_language(repo, "zh_CN", pot_v1, "0.7.6", FakeProvider(), logger=lambda *_: None)
    ws = load_workspace(repo, "zh_CN")
    ws.save_fix_requests([{"id": "1", "msgid": "Start Mission", "problem": "looks wrong", "status": "open"}])
    plans = plan_all(repo, pot_v1)
    assert plans[0].fix_requests == 1 and plans[0].pending == 0
    assert github_matrix(plans) == {"include": [{"lang": "zh_CN", "language_name": "Simplified Chinese", "pending": 0}]}
    table = render_plan(plans, pot_v1, "0.7.6")
    assert "apply 1 fix request(s)" in table and "| Fix requests |" in table
    # applied requests are not work
    ws.save_fix_requests([{"id": "1", "msgid": "Start Mission", "status": "applied", "applied_version": "2"}])
    plans = plan_all(repo, pot_v1)
    assert plans[0].fix_requests == 0
    assert github_matrix(plans) == {"include": []}


def test_plan_new_language_fix_requests_need_manual_start(repo, pot_v1):
    from runner.workspace import load_workspace

    ws = load_workspace(repo, "zh_CN")
    ws.save_fix_requests([{"id": "1", "msgid": "Start Mission", "problem": "looks wrong", "status": "open"}])
    plans = plan_all(repo, pot_v1)
    assert plans[0].is_new is True and plans[0].fix_requests == 1
    assert github_matrix(plans) == {"include": []}


def test_plan_inline_fix_lang_counts_as_work(repo, pot_v1):
    run_language(repo, "zh_CN", pot_v1, "0.7.6", FakeProvider(), logger=lambda *_: None)
    plans = plan_all(repo, pot_v1, inline_fix_lang="zh_CN")
    assert plans[0].fix_requests == 1
    assert github_matrix(plans)["include"][0]["lang"] == "zh_CN"
    with pytest.raises(ValueError, match="fix-lang"):
        plan_all(repo, pot_v1, ["zh_CN"], inline_fix_lang="ja")


def test_plan_discovers_multiple_languages(repo, tmp_path, pot_v1):
    make_repo(tmp_path, lang="ja")  # adds translations/ndiv_translation_ja next to the zh_CN workspace
    assert discover_languages(repo) == ["ja", "zh_CN"]
    plans = plan_all(repo, pot_v1)
    assert [p.lang for p in plans] == ["ja", "zh_CN"]
    assert all(p.pending == 24 for p in plans)
    filtered = plan_all(repo, pot_v1, ["zh_CN"])
    assert [p.lang for p in filtered] == ["zh_CN"]
