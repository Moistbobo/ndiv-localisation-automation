from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pytest

from runner.release import available_languages, latest_game_version, main, prepare_release
from runner.workspace import discover_languages, load_workspace


def _write_notes(repo: Path, lang: str, text: str) -> None:
    path = repo / ".github" / "release_notes" / f"{lang}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _make_workspace(
    repo: Path,
    lang: str,
    *,
    version: str = "2",
    enabled: bool = True,
    translated: bool = True,
    out_exists: bool = True,
    language_name: str = "Test",
    po_language: str = "Test",
    install_filename: str | None = None,
    po_body: str = "msgid \"Hello\"\nmsgstr \"Translated\"\n",
) -> Path:
    ws = repo / "translations" / f"ndiv_translation_{lang}"
    (ws / "work").mkdir(parents=True, exist_ok=True)
    (ws / "out").mkdir(parents=True, exist_ok=True)
    cfg = {
        "lang": lang,
        "language_name": language_name,
        "po_language": po_language,
        "pot": "data/source.pot",
        "output": f"out/{lang}.po",
        "install_filename": install_filename or f"{po_language}_{{version}}.po",
        "translation_version": version,
        "enabled": enabled,
    }
    (ws / "work" / "config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    units = [{"i": 0, "msgid": "Hello", "msgstr": "Translated" if translated else "", "layer": "player"}]
    (ws / "work" / "units.json").write_text(json.dumps(units, ensure_ascii=False, indent=1), encoding="utf-8")
    if out_exists:
        (ws / "out" / f"{lang}.po").write_text(po_body, encoding="utf-8")
    return ws


def _base_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    (repo / "pot").mkdir(parents=True)
    (repo / "pot" / "ndiv-0.7.7.pot").write_text("", encoding="utf-8")
    _write_notes(repo, "ja", "## 日本語\n\nNDIV {game_version} の AI 生成翻訳です。\n\n- [{asset_name}]({asset_url}) から `.po` を展開\n")
    _write_notes(repo, "zh_TW", "## 繁體中文\n\n這是 NDIV {game_version} 的 AI 生成翻譯。\n\n- 從 [{asset_name}]({asset_url}) 解壓縮 `.po`\n")
    return repo


def test_prepare_release_combines_available_languages(tmp_path):
    repo = _base_repo(tmp_path)
    _make_workspace(repo, "zh_TW", version="3", language_name="Traditional Chinese", po_language="繁體中文",
                    install_filename="繁體中文_{version}.po", po_body="zh_TW v3 catalogue\n")
    _make_workspace(repo, "ja", version="2", language_name="Japanese", po_language="日本語",
                    install_filename="日本語_{version}.po", po_body="ja v2 catalogue\n")
    # Not available: disabled, untranslated/new, or missing output catalogue.
    _make_workspace(repo, "fr", enabled=False, version="4", language_name="French", po_language="Français")
    _make_workspace(repo, "la", translated=False, language_name="Latin", po_language="Latina")
    _make_workspace(repo, "de", out_exists=False, language_name="German", po_language="Deutsch")

    out_dir = tmp_path / "release"
    manifest = prepare_release(repo, tag="1700000000", out_dir=out_dir)

    assert manifest["tag"] == "1700000000"
    assert manifest["title"] == "NDIV 0.7.7 translations 1700000000"
    assert manifest["game_version"] == "0.7.7"
    assert [item["lang"] for item in manifest["languages"]] == ["ja", "zh_TW"]
    assert (out_dir / "title.txt").read_text(encoding="utf-8").strip() == manifest["title"]

    notes = (out_dir / "notes.md").read_text(encoding="utf-8")
    assert notes.startswith("AI-generated translations for NDIV 0.7.7.")
    assert "### Installing" in notes
    assert "Download the `.zip` for your language below" in notes
    assert "**Settings > Gameplay > Language**" in notes
    assert "## 日本語\n\nNDIV 0.7.7 の AI 生成翻訳です。" in notes
    assert "## 繁體中文\n\n這是 NDIV 0.7.7 的 AI 生成翻譯。" in notes
    assert "Latine" not in notes and "Français" not in notes and "Deutsch" not in notes
    ja_url = "https://github.com/Moistbobo/ndiv-localisation-automation/releases/download/1700000000/ja_2.zip"
    zh_url = "https://github.com/Moistbobo/ndiv-localisation-automation/releases/download/1700000000/zh_TW_3.zip"
    assert f"- [ja_2.zip]({ja_url}) から `.po` を展開" in notes
    assert f"- 從 [zh_TW_3.zip]({zh_url}) 解壓縮 `.po`" in notes
    assert f"- [ja_2.zip]({ja_url}) — contains `日本語_2.po` (Japanese / 日本語)" in notes
    assert f"- [zh_TW_3.zip]({zh_url}) — contains `繁體中文_3.po` (Traditional Chinese / 繁體中文)" in notes
    assert "{" not in notes

    assets = (out_dir / "assets.txt").read_text(encoding="utf-8").splitlines()
    assert [Path(a).name for a in assets] == ["ja_2.zip", "zh_TW_3.zip"]
    for asset, entry, source in (
        (out_dir / "ja_2.zip", "日本語_2.po", repo / "translations" / "ndiv_translation_ja" / "out" / "ja.po"),
        (out_dir / "zh_TW_3.zip", "繁體中文_3.po", repo / "translations" / "ndiv_translation_zh_TW" / "out" / "zh_TW.po"),
    ):
        with zipfile.ZipFile(asset) as zf:
            assert zf.namelist() == [entry]
            assert zf.read(entry) == source.read_bytes()


def test_prepare_release_allows_explicit_game_version_and_rejects_bad_tag(tmp_path):
    repo = _base_repo(tmp_path)
    _make_workspace(repo, "ja", version="2", language_name="Japanese", po_language="日本語",
                    install_filename="日本語_{version}.po")
    out_dir = tmp_path / "release"
    manifest = prepare_release(repo, tag="42", out_dir=out_dir, game_version="0.8.0")
    assert manifest["title"] == "NDIV 0.8.0 translations 42"
    assert "NDIV 0.8.0" in (out_dir / "notes.md").read_text(encoding="utf-8")
    for bad in ("v2", "v3", "2026-12-18", "", "12.5"):
        with pytest.raises(ValueError):
            prepare_release(repo, tag=bad, out_dir=out_dir)


def test_prepare_release_requires_notes_and_an_available_language(tmp_path):
    repo = _base_repo(tmp_path)
    _make_workspace(repo, "ja", version="2", language_name="Japanese", po_language="日本語",
                    install_filename="日本語_{version}.po")
    (repo / ".github" / "release_notes" / "ja.md").unlink()
    with pytest.raises(ValueError, match="ja.md"):
        prepare_release(repo, tag="1700000000", out_dir=tmp_path / "release")

    empty = tmp_path / "empty"
    (empty / "pot").mkdir(parents=True)
    (empty / "pot" / "ndiv-0.7.7.pot").write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="no available languages"):
        prepare_release(empty, tag="1700000000", out_dir=tmp_path / "release-empty")


def test_every_releasable_language_in_this_repo_has_release_notes():
    repo = Path(__file__).resolve().parents[1]
    missing = [
        ws.lang
        for ws in available_languages(repo)
        if not (repo / ".github" / "release_notes" / f"{ws.lang}.md").is_file()
    ]
    assert missing == []


def test_every_enabled_workspace_in_this_repo_has_release_notes():
    # An enabled workspace with no notes yet will break the next Release run as soon as its
    # first translation lands, so catch it in CI the moment the workspace is added.
    repo = Path(__file__).resolve().parents[1]
    missing = [
        lang
        for lang in discover_languages(repo)
        if load_workspace(repo, lang).config.get("enabled", True) is not False
        and not (repo / ".github" / "release_notes" / f"{lang}.md").is_file()
    ]
    assert missing == []


def test_latest_game_version_uses_numeric_order(tmp_path):
    (tmp_path / "pot").mkdir()
    (tmp_path / "pot" / "ndiv-0.7.9.pot").write_text("", encoding="utf-8")
    (tmp_path / "pot" / "ndiv-0.7.10.pot").write_text("", encoding="utf-8")
    assert latest_game_version(tmp_path) == "0.7.10"


def test_release_cli_prepare(tmp_path, capsys):
    repo = _base_repo(tmp_path)
    _make_workspace(repo, "ja", version="2", language_name="Japanese", po_language="日本語",
                    install_filename="日本語_{version}.po")
    out_dir = tmp_path / "release"
    assert main(["prepare", "--repo", str(repo), "--tag", "123", "--out-dir", str(out_dir)]) == 0
    manifest = json.loads(capsys.readouterr().out)
    assert manifest["tag"] == "123" and manifest["title"] == "NDIV 0.7.7 translations 123"
    assert (out_dir / "notes.md").is_file()
