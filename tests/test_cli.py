from __future__ import annotations

import json

import pytest

from runner.cli import build_parser, main, make_provider
from runner.pot import bump_version, derive_pot_version
from runner.providers import FakeProvider, OpenAICompatProvider


def test_derive_pot_version(tmp_path):
    assert derive_pot_version(tmp_path / "ndiv-0.7.7.pot") == "0.7.7"
    assert derive_pot_version(tmp_path / "ndiv-0.7.6.pot") == "0.7.6"
    with pytest.raises(ValueError):
        derive_pot_version(tmp_path / "ndiv.pot")


def test_bump_version():
    assert bump_version("1") == "2"
    assert bump_version("41") == "42"
    # legacy major.minor.patch labels migrate through their patch number
    assert bump_version("v1.0.1") == "2"
    assert bump_version("1.2.9") == "10"
    with pytest.raises(ValueError):
        bump_version("v1.0")
    with pytest.raises(ValueError):
        bump_version("latest")


def test_next_translation_version_is_strictly_increasing(repo):
    from runner.translate import next_translation_version
    from runner.workspace import load_workspace

    ws = load_workspace(repo, "zh_CN")
    assert next_translation_version(ws, "2") == "3"
    dist = ws.root / "dist"
    dist.mkdir(exist_ok=True)
    (dist / "简体中文_7.po").write_text("x", encoding="utf-8")
    assert next_translation_version(ws, "2") == "8"   # existing delivered integer wins
    (dist / "简体中文_7.po").unlink()
    (dist / "简体中文_v1.0.7.po").write_text("x", encoding="utf-8")
    assert next_translation_version(ws, "v1.0.1") == "8"  # legacy deliverable is respected too


def test_validate_requested_version_enforces_strictly_increasing_integer(repo):
    from runner.translate import validate_requested_version
    from runner.workspace import load_workspace

    ws = load_workspace(repo, "zh_CN")
    # legacy baseline v1.0.1 -> next free integer is 2
    assert validate_requested_version(ws, "v1.0.1", "2") == "2"
    assert validate_requested_version(ws, "v1.0.1", "9") == "9"
    assert validate_requested_version(ws, "v1.0.1", " 9 ") == "9"
    for bad in ("1", "0", "-2", "v2.0.0", "2.0", "latest", "02"):
        with pytest.raises(ValueError):
            validate_requested_version(ws, "v1.0.1", bad)
    # a delivered integer raises the floor even when the config is stale
    dist = ws.root / "dist"
    dist.mkdir(exist_ok=True)
    (dist / "简体中文_7.po").write_text("x", encoding="utf-8")
    with pytest.raises(ValueError):
        validate_requested_version(ws, "v1.0.1", "2")
    assert validate_requested_version(ws, "v1.0.1", "8") == "8"


def test_run_cli_rejects_non_increasing_translation_version(repo, pot_v1, tmp_path, capsys):
    from runner.workspace import load_workspace

    reports = tmp_path / "reports"
    base = ["run", "--repo", str(repo), "--pot", str(pot_v1), "--lang", "zh_CN", "--pot-version", "0.7.6",
            "--provider", "fake", "--dry-run", "--report-dir", str(reports)]
    assert main(base + ["--translation-version", "1"]) == 2
    assert "strictly increasing" in capsys.readouterr().err
    assert main(base + ["--translation-version", "v2.0.0"]) == 2
    assert "plain integer" in capsys.readouterr().err
    ws = load_workspace(repo, "zh_CN")
    assert ws.config["translation_version"] == "v1.0.1"   # untouched by rejected runs
    assert main(base + ["--translation-version", "5"]) == 0
    data = json.loads((reports / "zh_CN.json").read_text(encoding="utf-8"))
    assert data["translation_version"] == "5"
    assert data["dist_file"].endswith("_5.po")
    assert ws.config["translation_version"] == "5"


def test_workspace_cli_uses_shared_tool(repo):
    from runner.workspace import CLI_SCRIPT, load_workspace

    assert CLI_SCRIPT.is_file() and CLI_SCRIPT.parent.name == "tools"
    ws = load_workspace(repo, "zh_CN")
    assert not (ws.root / "tools" / "ndiv_loc.py").exists()
    result = ws.cli("build")
    assert result.returncode == 0
    assert (ws.root / "work" / "units.json").is_file()


def test_make_provider(monkeypatch):
    assert isinstance(make_provider("fake", "zh_CN"), FakeProvider)
    with pytest.raises(ValueError, match="unknown provider"):
        make_provider("nope", "zh_CN")
    for var in ("LLM_API_KEY", "LLM_MODEL", "LLM_API_KEY_ZH_CN", "LLM_MODEL_ZH_CN", "LOC_PROVIDER"):
        monkeypatch.delenv(var, raising=False)
    with pytest.raises(ValueError, match="no model"):
        make_provider("openai_compat", "zh_CN")
    monkeypatch.setenv("LLM_MODEL", "base-model")
    with pytest.raises(ValueError, match="no API key"):
        make_provider("openai_compat", "zh_CN")
    monkeypatch.setenv("LLM_API_KEY", "k")
    monkeypatch.setenv("LLM_MODEL_ZH_CN", "zh-model")
    monkeypatch.setenv("LLM_BASE_URL_ZH_CN", "https://llm.example/v1")
    provider = make_provider("openai_compat", "zh_CN")
    assert isinstance(provider, OpenAICompatProvider)
    assert provider.model == "zh-model" and provider.base_url == "https://llm.example/v1"


def test_plan_cli_writes_outputs(repo, pot_v1, tmp_path, capsys):
    out = tmp_path / "plan.json"
    gh_out = tmp_path / "gh_output.txt"
    summary = tmp_path / "plan.md"
    rc = main(["plan", "--repo", str(repo), "--pot", str(pot_v1), "--pot-version", "0.7.6",
               "--out", str(out), "--summary", str(summary), "--github-output", str(gh_out)])
    assert rc == 0
    payload = json.loads(out.read_text(encoding="utf-8"))
    # a brand-new language is not scheduled automatically
    assert payload["matrix"] == {"include": []}
    assert payload["plans"][0]["is_new"] is True and payload["plans"][0]["allow_new"] is False
    table = summary.read_text(encoding="utf-8")
    assert "mini.pot" in table and "0.7.6" in table and "| `zh_CN` | Simplified Chinese | 24 | 0 | 24 |" in table
    assert "manual start required" in table
    gh = dict(line.split("=", 1) for line in gh_out.read_text(encoding="utf-8").splitlines())
    assert json.loads(gh["matrix"]) == payload["matrix"]
    assert gh["any_pending"] == "false"
    assert "pending=24" in capsys.readouterr().err

    # a manual start naming the language schedules it
    gh_manual = tmp_path / "gh_manual.txt"
    rc = main(["plan", "--repo", str(repo), "--pot", str(pot_v1), "--languages", "zh_CN",
               "--start-new", "--out", str(out), "--summary", str(summary), "--github-output", str(gh_manual)])
    assert rc == 0
    expected = {"include": [{"lang": "zh_CN", "language_name": "Simplified Chinese", "pending": 24}]}
    assert json.loads(out.read_text(encoding="utf-8"))["matrix"] == expected
    gh = dict(line.split("=", 1) for line in gh_manual.read_text(encoding="utf-8").splitlines())
    assert json.loads(gh["matrix"]) == expected
    assert gh["any_pending"] == "true"


def test_plan_cli_empty_matrix_when_up_to_date(repo, pot_v1, tmp_path):
    main(["run", "--repo", str(repo), "--pot", str(pot_v1), "--lang", "zh_CN", "--pot-version", "0.7.6",
          "--provider", "fake", "--dry-run", "--report-dir", str(tmp_path / "reports")])
    gh_out = tmp_path / "gh_output.txt"
    assert main(["plan", "--repo", str(repo), "--pot", str(pot_v1), "--github-output", str(gh_out)]) == 0
    gh = dict(line.split("=", 1) for line in gh_out.read_text(encoding="utf-8").splitlines())
    assert json.loads(gh["matrix"]) == {"include": []}
    assert gh["any_pending"] == "false"


def test_run_cli_dry_run_fake_provider(repo, pot_v1, tmp_path, capsys):
    reports = tmp_path / "reports"
    gh_out = tmp_path / "gh_output.txt"
    rc = main([
        "run", "--repo", str(repo), "--pot", str(pot_v1), "--lang", "zh_CN", "--pot-version", "0.7.6",
        "--provider", "fake", "--dry-run", "--report-dir", str(reports), "--github-output", str(gh_out),
    ])
    assert rc == 0
    md = (reports / "zh_CN.md").read_text(encoding="utf-8")
    assert "complete" in md and "Simplified Chinese" in md
    assert "dry run" in md
    data = json.loads((reports / "zh_CN.json").read_text(encoding="utf-8"))
    assert data["status"] == "updated" and data["pr_url"] is None
    assert data["dist_file"].endswith("简体中文_2.po")
    gh = dict(line.split("=", 1) for line in gh_out.read_text(encoding="utf-8").splitlines())
    assert gh["status"] == "updated" and gh["translation_version"] == "2"
    assert "status=updated" in capsys.readouterr().err


def test_run_cli_inline_fix_options(repo, pot_v1, tmp_path):
    reports = tmp_path / "reports"
    base = ["run", "--repo", str(repo), "--pot", str(pot_v1), "--lang", "zh_CN", "--pot-version", "0.7.6",
            "--provider", "fake", "--dry-run", "--report-dir", str(reports)]
    assert main(base) == 0
    rc = main(base + ["--fix-msgid", "Start Mission", "--fix-problem", "wrong tone",
                      "--fix-translation", "【内联】Start Mission"])
    assert rc == 0
    data = json.loads((reports / "zh_CN.json").read_text(encoding="utf-8"))
    assert data["status"] == "updated"
    assert [(f["id"], f["origin"], f["source"], f["new"]) for f in data["fixes_applied"]] == [
        ("inline", "inline", "explicit", "【内联】Start Mission")
    ]
    assert data["translation_version"] == "3"
    # fix options without a msgid are rejected
    assert main(base + ["--fix-translation", "x"]) == 2


def test_run_cli_unknown_language_exits_2(repo, pot_v1, tmp_path):
    rc = main(["run", "--repo", str(repo), "--pot", str(pot_v1), "--lang", "xx", "--pot-version", "0.7.6",
               "--provider", "fake", "--dry-run", "--report-dir", str(tmp_path / "reports")])
    assert rc == 2


def test_parser_accepts_documented_flags():
    args = build_parser().parse_args(["run", "--repo", ".", "--pot", "pot/ndiv-0.7.7.pot", "--lang", "ja", "--limit", "50"])
    assert args.lang == "ja" and args.limit == 50 and args.provider is None
