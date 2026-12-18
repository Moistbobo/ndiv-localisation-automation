"""Regenerate the fixture POTs (mini.pot and mini_v2.pot) used by the test suite.

Run from the repo root:  python tests/fixtures/make_mini_pot.py
"""
from __future__ import annotations

from pathlib import Path

import polib

HERE = Path(__file__).resolve().parent

# (comment, [(file, key)], msgid)
V1 = [
    ("interface", [("scripts/main_menu.gd", "12")], "Start Mission"),
    ("interface", [("scripts/settings_menu.gd", "4")], "Settings"),
    ("interface", [("scripts/confirm_dialog.gd", "8")], "Are you sure?"),
    ("interface", [("scripts/mission_board.gd", "20")], "Destroy %s targets"),
    ("interface", [("scripts/hud.gd", "88")], "SORTIE\n%s remaining"),
    ("interface\nThe [word] at the start picks the face: leave it in English.",
     [("scripts/radio_display.gd", "15")], "[sad] I'm sorry."),
    ("interface", [("scripts/hud.gd", "99")], "  ALIGNED  "),
    ("interface", [("scripts/hud.gd", "101")], "BETA incoming!"),
    ("interface", [("scripts/pause_menu.gd", "2")], "Resume"),
    ("interface", [("scripts/pause_menu.gd", "3")], "Quit to Title"),
    ("radio. Speaker: 01", [("scripts/radio_lines_prologue.json", "lines.0")], "Copy that, lead."),
    ("radio. Speaker: 01", [("scripts/radio_lines_prologue.json", "lines.1")], "Moving in!"),
    ("radio. Speaker: 02", [("scripts/radio_lines_prologue.json", "lines.2")], "What was that?"),
    ("radio, base PA. Speaker: HQ", [("scripts/radio_lines_prologue.json", "lines.3")], "All units, hold position."),
    ("radio. Speaker: 01", [("scripts/radio_lines_prologue.json", "lines.4")], "%s, you're clear to engage."),
    ("briefing", [("scripts/briefing.gd", "3")], "Operation Seawall begins at dawn."),
    ("briefing", [("scripts/briefing.gd", "4")], "Escort the convoy to Kitayama."),
    ("mission", [("scripts/mission_01.gd", "1")], "Destroy the Laser-class"),
    ("mission", [("scripts/mission_01.gd", "2")], "Escort the convoy"),
    ("mission", [("scripts/mission_01.gd", "3")], "Return to base"),
    ("character. Speaker: kagari", [("data/chat.json", "a")], "I don't know what you mean."),
    ("character. Speaker: yuma", [("data/chat.json", "b")], "You're not alone."),
    ("archive", [("scripts/archive.gd", "1")], "The BETA first appeared in 1973."),
    ("archive", [("scripts/archive.gd", "2")], "Hives are the BETA's foothold on Earth."),
    ("dev", [("scripts/crash.gd", "10")], "Crash report saved."),
    ("internal", [("scripts/net.gd", "1")], "Content-Type: application/json"),
    ("ai_prompt", [("scripts/ai_chat.gd", "1")], "Reply with the one word READY."),
]

# v2: "Settings" reworded, "Resume" removed, three interface entries added.
V2 = [e for e in V1 if e[2] != "Resume"]
V2 = [
    ("interface", [("scripts/settings_menu.gd", "4")], "Settings Menu") if e[2] == "Settings" else e
    for e in V2
]
V2[2:2] = [
    ("interface", [("scripts/confirm_dialog.gd", "9")], "Confirm"),
    ("interface", [("scripts/confirm_dialog.gd", "10")], "Cancel"),
]


def build(entries, out_path: Path) -> None:
    po = polib.POFile(wrapwidth=0)
    po.metadata = {
        "Project-Id-Version": "Never Die in Vain (fixture)",
        "MIME-Version": "1.0",
        "Content-Type": "text/plain; charset=UTF-8",
        "Content-Transfer-Encoding": "8bit",
    }
    for comment, occurrences, msgid in entries:
        po.append(polib.POEntry(msgid=msgid, msgstr="", comment=comment, occurrences=occurrences))
    po.save(str(out_path))


if __name__ == "__main__":
    build(V1, HERE / "mini.pot")
    build(V2, HERE / "mini_v2.pot")
    print("wrote mini.pot and mini_v2.pot")
