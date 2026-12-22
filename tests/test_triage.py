from __future__ import annotations

import shutil

from runner.cli import main
from runner.triage import flag_suspects, previous_pot


def test_flags_debug_prompts_and_reworded_skip_rules_but_not_player_text():
    skipped = ["Return only one complete game plan on the same map. Preserve unrelated groups."]
    added = [
        ("Return only one complete game plan on this map. Preserve unrelated groups.", "a.gd"),
        ("Supply an absolute --mk-request=... path.", "b.gd"),
        ("hl_b_open", "c.gd"),
        ("Open the hangar and pick a pilot.", "d.gd"),
        ("READY?", "d.gd"),
    ]
    flagged = {s.msgid for s in flag_suspects(added, skipped)}
    assert flagged == {msgid for msgid, where in added if where != "d.gd"}


def test_lists_the_rest_of_a_file_when_suspects_are_common_there():
    added = [("hl_b_open", "log.gd"), ("the card started neither", "log.gd"), ("Open the hangar", "ui.gd")]
    assert [(s.msgid, s.reason) for s in flag_suspects(added, [])][1:] == [
        ("the card started neither", "same file as other suspects")]


def test_previous_pot_is_numeric_and_plan_summary_includes_triage(repo, pot_v1, pot_v2, tmp_path):
    (repo / "pot").mkdir()
    for name, src in (("0.7.8", pot_v1), ("0.7.9", pot_v1), ("0.7.10", pot_v2)):
        shutil.copyfile(src, repo / "pot" / f"ndiv-{name}.pot")
    newest = repo / "pot" / "ndiv-0.7.10.pot"
    assert previous_pot(repo, newest).name == "ndiv-0.7.9.pot"
    assert previous_pot(repo, repo / "pot" / "ndiv-0.7.8.pot") is None
    summary = tmp_path / "plan.md"
    assert main(["plan", "--repo", str(repo), "--pot", str(newest), "--summary", str(summary),
                 "--out", str(tmp_path / "plan.json")]) == 0
    assert "`ndiv-0.7.9.pot` to `ndiv-0.7.10.pot`" in summary.read_text(encoding="utf-8")
