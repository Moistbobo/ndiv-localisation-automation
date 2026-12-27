"""`game-ja`: the game's own Japanese wins over a machine translation."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import polib
import pytest

from conftest import FIXTURES, make_repo

TOOL = Path(__file__).resolve().parents[1] / "tools" / "ndiv_loc.py"

POT = '''msgid ""
msgstr ""
"Content-Type: text/plain; charset=UTF-8\\n"

#. radio. Speaker: KU
#. Japanese in the game: [dry] コントロールでNOE飛行に入って。
msgid "[serious] Ctrl to go into NOE flight."
msgstr ""

#. radio. Speaker: 01
#. Japanese in the game: まだ地上? 急いで！ 早く！
msgid "  Still on the ground? Hurry!  "
msgstr ""

#. interface
#. Japanese in the game: 経路：{route_east_ja}
msgid "ROUTE: {route_east}"
msgstr ""

#. radio. Speaker: S2
#. Japanese in the game: 了解。
#. Japanese in the game: わかりました。
msgid "Copy."
msgstr ""

#. radio. Speaker: S2
#. Japanese in the game: 下がれ。
msgid "Fall back."
msgstr ""

#. radio. Speaker: CP
#. Japanese in the game: タカフォー…シグナルロスト。
msgid "Taka-4... signal lost."
msgstr ""

#. interface
#. Japanese in the game: シミュレーター演習
msgid "SIMULATOR: ROUND 1"
msgstr ""
'''


def run(ws: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(TOOL), "--root", str(ws), *args],
                          capture_output=True, text=True, encoding="utf-8")


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    ws = make_repo(tmp_path, lang="ja") / "translations" / "ndiv_translation_ja"
    (ws / "data" / "source.pot").write_text(POT, encoding="utf-8")
    config_path = ws / "work" / "config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    config.update(lang="ja", output="out/ja.po", game_japanese=True)
    config_path.write_text(json.dumps(config), encoding="utf-8")
    old = polib.pofile(POT)
    for entry in old:
        entry.msgstr = entry.msgid if "{" in entry.msgid else "古い訳"
        if entry.msgid.startswith("  "):
            entry.msgstr = "  古い訳  "
        if entry.msgid.startswith("["):
            entry.msgstr = "[serious] 古い訳"
    old.save(str(ws / "out" / "ja.po"))
    return ws


def catalogue(ws: Path) -> dict[str, str]:
    assert run(ws, "build").returncode == 0
    result = run(ws, "game-ja")
    assert result.returncode == 0, result.stderr
    assert run(ws, "export").returncode == 0
    return {e.msgid: e.msgstr for e in polib.pofile(str(ws / "out" / "ja.po"))}


def test_game_line_becomes_the_subtitle(workspace):
    out = catalogue(workspace)
    # Face tag from the source, voice direction dropped, spoken key shown as the key cap.
    assert out["[serious] Ctrl to go into NOE flight."] == "[serious] CtrlでNOE飛行に入って。"
    # Source whitespace kept, ASCII punctuation widened, no space after a full-width mark.
    assert out["  Still on the ground? Hurry!  "] == "  まだ地上？急いで！早く！  "
    assert out["Fall back."] == "下がれ。"
    assert out["Taka-4... signal lost."] == "タカ4…シグナルロスト。"


def test_unusable_game_lines_are_reported_not_applied(workspace):
    out = catalogue(workspace)
    assert out["ROUTE: {route_east}"] == "ROUTE: {route_east}"
    assert out["Copy."] == "古い訳"
    assert out["SIMULATOR: ROUND 1"] == "古い訳"
    report = (workspace / "out" / "game_ja_report.txt").read_text(encoding="utf-8")
    assert "placeholders differ" in report and "several game lines" in report


def test_hand_fixed_entries_are_left_alone(workspace):
    (workspace / "work" / "fix_requests.json").write_text(
        json.dumps({"requests": [{"msgid": "Fall back.", "status": "applied"}]}), encoding="utf-8")
    assert catalogue(workspace)["Fall back."] == "古い訳"


def test_refuses_a_workspace_without_game_japanese(tmp_path):
    ws = make_repo(tmp_path) / "translations" / "ndiv_translation_zh_CN"
    (ws / "data" / "source.pot").write_bytes((FIXTURES / "mini.pot").read_bytes())
    assert run(ws, "build").returncode == 0
    assert "game_japanese" in run(ws, "game-ja").stderr
