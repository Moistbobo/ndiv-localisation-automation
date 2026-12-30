from __future__ import annotations

import json
import subprocess
from pathlib import Path

import httpx
import pytest

from runner.announce import (build, build_messages, change_lines, notes_box,
                             post_messages, read_notes, translate_notes)
from runner.providers import ProviderError, TranslationResponse
from runner.publish import PublishError

WEBHOOK = "https://discord.test/api/webhooks/1/SECRET?thread_id=42"


class Translator:
    def __init__(self, skip: int = 0):
        self.skip = skip

    def translate(self, request):
        ids = [e["i"] for e in request.entries][self.skip:]
        return TranslationResponse(translations={i: f"translated {i}" for i in ids})


def language(lang, version, native="日本語", name="Japanese"):
    return {"lang": lang, "translation_version": version, "po_language": native, "language_name": name}


def test_notes_survive_the_github_editor_and_may_be_empty():
    body = "intro\n\n" + notes_box("- one\n- two") + "\n| Language | Last release |"
    assert read_notes(body.replace("\n", "\r\n")) == "- one\n- two"
    assert read_notes(notes_box("")) == ""
    assert read_notes("no heading") is None
    # the hidden markers of an older PR body: notes typed outside them still count (PR #70)
    old = "## Release notes\n\n- typed above\n\n<!-- notes:start -->\n\n<!-- notes:end -->\n\n| Language |"
    assert read_notes(old) == "- typed above"


def test_translation_is_complete_or_fails():
    assert translate_notes(Translator(), "Hi", {"de": "Deutsch", "ja": "日本語"}) == {
        "de": "translated 0", "ja": "translated 1"}
    with pytest.raises(ProviderError, match="no translation for de"):
        translate_notes(Translator(skip=1), "Hi", {"de": "Deutsch", "ja": "日本語"})


def test_changes_compare_with_the_previous_release():
    languages = [language("ja", "11"), language("ko", "1", "한국어", "Korean"), language("de", "7")]
    assert change_lines(languages, {"ja": "10", "de": "7", "la": "4"}) == [
        "• 日本語 (Japanese): v10 → v11", "• 한국어 (Korean): new, v1", "• la: no longer included"]
    assert change_lines([language("de", "7")], {"de": "7"}) == ["• No translation version changes"]


def test_message_without_notes():
    manifest = {"game_version": "0.7.13", "languages": [language("ja", "11")], "release_notes": ""}
    assert build_messages(manifest, {"ja": "10"}, "https://x/r") == [
        "# NDIV 0.7.13 translations\n**Changes**\n• 日本語 (Japanese): v10 → v11\n\n**Download:** https://x/r"]


def test_long_message_splits_between_languages_and_loses_nothing():
    languages = [language(f"l{n}", "1", f"Native{n}") for n in range(12)]
    translations = {item["lang"]: f"{item['lang']} " + "x" * 400 for item in languages}
    manifest = {"game_version": "1.0", "languages": languages, "release_notes": "y" * 4500,
                "translations": translations}
    messages = build_messages(manifest, {}, "https://x/r")
    assert len(messages) > 1 and all(len(m) <= 2000 for m in messages)
    assert "".join(messages).count("y") >= 4500
    for lang, text in translations.items():
        assert sum(text in m for m in messages) == 1, lang
    assert messages[-1].endswith("**Download:** https://x/r")


def test_post_keeps_the_thread_waits_out_rate_limits_and_mentions_nobody():
    seen, waits = [], []
    replies = iter([httpx.Response(429, headers={"retry-after": "3"}), httpx.Response(200), httpx.Response(200)])

    def handler(request):
        seen.append((dict(request.url.params), json.loads(request.content)))
        return next(replies)

    post_messages(WEBHOOK, ["a", "b"], transport=httpx.MockTransport(handler), sleep=waits.append)
    assert [body["content"] for _, body in seen] == ["a", "a", "b"] and waits == [3.0]
    assert all(params == {"thread_id": "42", "wait": "true"} for params, _ in seen)
    assert seen[0][1]["allowed_mentions"] == {"parse": []}


@pytest.mark.parametrize("handler", [
    lambda request: httpx.Response(404, text="Unknown Webhook"),
    lambda request: (_ for _ in ()).throw(httpx.ConnectError(f"cannot reach {request.url}")),
])
def test_post_errors_do_not_leak_the_webhook(handler):
    with pytest.raises(PublishError) as error:
        post_messages(WEBHOOK, ["a"], transport=httpx.MockTransport(handler))
    assert "SECRET" not in str(error.value)


def fake_gh(body):
    pr = {"merged_at": "now", "base": {"ref": "release"}, "head": {"ref": "prepare-release"}, "body": body,
          "html_url": "https://x/pull/1"}

    def run(cmd, cwd, check=True):
        if cmd[1] == "api":
            out = [pr]
        elif cmd[2] == "list":
            out = [{"tagName": "1"}]
        else:
            out = {"assets": [{"name": "zh_TW_2.zip"}]}
        return subprocess.CompletedProcess(cmd, 0, json.dumps(out), "")

    return run


def make_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    ws = repo / "translations" / "ndiv_translation_zh_TW"
    for folder in (repo / "pot", repo / ".github" / "release_notes", ws / "work", ws / "out"):
        folder.mkdir(parents=True)
    (repo / "pot" / "ndiv-0.7.7.pot").write_text("", encoding="utf-8")
    (repo / ".github" / "release_notes" / "zh_TW.md").write_text("## 繁體中文\n\nnotice\n\n### 安裝\nsteps", encoding="utf-8")
    (ws / "work" / "config.json").write_text(json.dumps({
        "lang": "zh_TW", "po_language": "繁體中文", "language_name": "Traditional Chinese",
        "output": "out/zh_TW.po", "install_filename": "x_{version}.po", "translation_version": "3"}),
        encoding="utf-8")
    (ws / "out" / "zh_TW.po").write_text('msgid "Hello"\nmsgstr "v"\n', encoding="utf-8")
    return repo


def test_build_puts_the_pr_notes_in_the_release_and_the_message(tmp_path):
    out = tmp_path / "out"
    build(make_repo(tmp_path), tag="9", out_dir=out, repository="o/r", commit="abc", provider=Translator(),
          runner=fake_gh(notes_box("Fixed a typo.")))
    notes = (out / "notes.md").read_text(encoding="utf-8")
    assert notes.startswith("Fixed a typo.\n\n### Installing")
    assert "## 繁體中文\n\ntranslated 0\n\n### 安裝" in notes
    assert "AI-generated" not in notes and "notice" not in notes
    [message] = json.loads((out / "discord.json").read_text(encoding="utf-8"))
    assert "v2 → v3" in message and "**繁體中文**\ntranslated 0" in message
    assert message.endswith("**Download:** https://github.com/o/r/releases/tag/9")


def test_build_without_notes_needs_no_model(tmp_path, monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    out = tmp_path / "out"
    build(make_repo(tmp_path), tag="9", out_dir=out, repository="o/r", commit="abc", runner=fake_gh(notes_box("")))
    assert "Release notes" not in (out / "discord.json").read_text(encoding="utf-8")


def test_build_stops_when_the_markers_were_deleted(tmp_path):
    with pytest.raises(PublishError, match="lost its notes heading"):
        build(make_repo(tmp_path), tag="9", out_dir=tmp_path / "out", repository="o/r", commit="abc",
              runner=fake_gh("my notes without the heading"))
    assert not (tmp_path / "out").exists()
