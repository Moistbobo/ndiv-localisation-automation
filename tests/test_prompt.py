from __future__ import annotations

from runner.prompt import build_static_prompt, build_user_prompt
from runner.workspace import load_workspace


def test_static_prompt_includes_docs_and_contract(repo):
    ws = load_workspace(repo, "zh_CN")
    text = build_static_prompt(ws)
    assert "Simplified Chinese (zh_CN)" in text
    assert "Translations" in text or "translations" in text
    assert '"translations"' in text
    assert "【译文】" not in text
    # reference documents are embedded verbatim
    assert "All proper names stay in Latin" in text          # glossary
    assert "You are translating player-facing strings" in text  # brief
    assert "| 01 | Kagari" in text                           # speaker map
    assert "sortie→出击" in text                             # term checks
    assert "convoy→护航队" in text
    assert "Stay in Latin" in text or "stay in Latin" in text
    # the manual workflow is explicitly overridden
    assert "ignore" in text.lower()
    # deterministic for caching: same input -> identical text
    assert text == build_static_prompt(ws)


def test_static_prompt_mentions_question_mark_rule(repo):
    ws = load_workspace(repo, "zh_CN")
    text = build_static_prompt(ws)
    assert "question mark" in text
    assert "？" in text


def test_user_prompt_lists_only_supplied_entries(repo):
    entries = [
        {"i": 3, "msgid": "Destroy %s targets", "main": "interface", "speaker_name": "",
         "refs": ["scripts/mission_board.gd"], "comment": "", "cats": ["interface"], "flags": []},
        {"i": 7, "msgid": "  ALIGNED  ", "main": "interface", "speaker_name": "Kagari",
         "refs": ["scripts/hud.gd"], "comment": "note"},
    ]
    text = build_user_prompt(entries)
    assert "2 entries" in text
    assert '"i": 3' in text and '"i": 7' in text
    assert "Start Mission" not in text
    assert '"speaker_name"' not in text.split('"i": 3')[1].split('"i": 7')[0]  # empty field dropped
    assert "Kagari" in text
    assert "scripts/hud.gd" in text and "note" in text
    assert text.rstrip().endswith("above.")


def test_user_prompt_carries_validator_feedback(repo):
    entries = [
        {"i": 3, "msgid": "Destroy %s targets", "previous_translation": "【译文】Destroy targets",
         "problem": "placeholders differ: ['%s'] -> []"},
    ]
    text = build_user_prompt(entries)
    assert '"previous_translation": "【译文】Destroy targets"' in text
    assert '"problem": "placeholders differ' in text
    assert "previous attempt" in text
