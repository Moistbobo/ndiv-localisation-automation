from __future__ import annotations

import json

import shutil
import threading

import polib

from runner.placeholders import dropped_grammar_placeholders
from runner.publish import Resume
from runner.providers import FakeProvider, ProviderError
from runner.report import render_report
from runner.translate import (
    RunOptions,
    index_validation_errors,
    parse_import_errors,
    run_language,
    select_chunks,
)
from runner.workspace import load_workspace

from conftest import make_repo, pot_index, set_translations

QUIET = lambda *a, **k: None  # noqa: E731


def _units_by_msgid(repo, lang="zh_CN"):
    return {u["msgid"]: u for u in load_workspace(repo, lang).units}


def _full(repo, pot, provider=None, options=None, version="0.7.6"):
    return run_language(repo, "zh_CN", pot, version, provider or FakeProvider(), options, logger=QUIET)


# -- small helpers ----------------------------------------------------------

def test_parse_import_errors():
    out = (
        "ERRORS: 3 (fix the map and run again)\n"
        "  [12] placeholders differ: ['%s'] -> [] :: 'Destroy %s targets'\n"
        "  [15] ASCII '?' used outside a placeholder; questions in this language use '；' :: 'Why?'\n"
        "  warn [16] identical to English (only OK for acronyms): 'BETA'\n"
        "  ... and 1 more\n"
    )
    errs = parse_import_errors(out)
    assert set(errs) == {12, 15}
    assert "placeholders differ" in errs[12]
    assert "ASCII '?'" in errs[15]


def test_select_chunks_limit_takes_whole_chunks():
    chunks = [{"chunk": "a", "count": 2}, {"chunk": "b", "count": 1}, {"chunk": "c", "count": 2}, {"chunk": "d", "count": 1}]
    assert [c["chunk"] for c in select_chunks(chunks, None)] == ["a", "b", "c", "d"]
    assert [c["chunk"] for c in select_chunks(chunks, 1)] == ["a"]      # always at least one chunk
    assert [c["chunk"] for c in select_chunks(chunks, 3)] == ["a", "b"]
    assert [c["chunk"] for c in select_chunks(chunks, 5)] == ["a", "b", "c"]  # adding c -> 5 exactly


# -- end-to-end runs against the real ndiv_loc.py ---------------------------

def test_full_run_fresh_workspace(repo, pot_v1):
    run = _full(repo, pot_v1)
    assert run.status == "updated"
    assert (run.pending_before, run.pending_after, run.translated) == (24, 0, 24)
    assert (run.player_total, run.non_player) == (24, 3)
    assert run.validation.errors == 0
    assert run.failed_chunks == [] and run.fallbacks == []
    assert run.chunks_planned == run.chunks_run > 1
    assert run.requests == run.chunks_run  # every chunk fits one batch in the fixture
    assert (run.previous_version, run.translation_version) == ("v1.0.1", "2")
    assert run.model == "fake-model" and run.provider == "fake"
    assert run.kept == 0

    ws = load_workspace(repo, "zh_CN")
    assert ws.config["translation_version"] == "2"
    assert run.dist_file == "translations/ndiv_translation_zh_CN/dist/简体中文_2.po"
    dist = repo / run.dist_file
    assert dist.is_file() and dist.read_bytes() == ws.out_po.read_bytes()

    po = polib.pofile(str(dist))
    assert po.metadata["Language"] == "简体中文"
    by_msgid = {e.msgid: e.msgstr for e in po if e.msgid}
    assert by_msgid["Start Mission"].startswith("【译文】")
    assert by_msgid["Crash report saved."] == ""              # dev layer stays English/empty
    assert by_msgid["Content-Type: application/json"] == ""   # internal
    assert by_msgid["Reply with the one word READY."] == ""   # AI prompt

    units = _units_by_msgid(repo)
    assert units["  ALIGNED  "]["msgstr"].startswith("  【译文】") and units["  ALIGNED  "]["msgstr"].endswith("  ")
    assert "？" in units["Are you sure?"]["msgstr"] and "?" not in units["Are you sure?"]["msgstr"]
    assert units["[sad] I'm sorry."]["msgstr"].startswith("[sad] 【译文】")
    assert units["SORTIE\n%s remaining"]["msgstr"].count("\n") == 1
    assert "%s" in units["%s, you're clear to engage."]["msgstr"]

    # consistency report was produced from the real tool; the fixture "convoy" term has no target match
    assert run.consistency is not None
    assert run.consistency.findings.get("term", 0) == 2

    # audit trail stays in the workspace
    assert (ws.work / "translations" / "tr_i01.json").exists()
    assert (ws.work / "maps" / "i01.json").exists()
    assert (ws.work / "chunks" / "manifest.tsv").exists()


def test_repair_loop_feeds_validator_errors_back(repo, pot_v1):
    idx = pot_index()
    provider = FakeProvider(faults={
        idx["Destroy %s targets"]: "drop_placeholder",
        idx["What was that?"]: "ascii_question",
        idx["SORTIE\n%s remaining"]: "wrong_newline",
    })
    run = _full(repo, pot_v1, provider)
    assert run.status == "updated"
    assert run.fallbacks == []
    assert run.repaired == 3
    # one extra request per faulted chunk (each fault lives in a different chunk)
    assert run.requests == run.chunks_run + 3

    units = _units_by_msgid(repo)
    assert "%s" in units["Destroy %s targets"]["msgstr"]
    assert "？" in units["What was that?"]["msgstr"] and "?" not in units["What was that?"]["msgstr"]
    assert units["SORTIE\n%s remaining"]["msgstr"].count("\n") == 1
    assert run.validation.errors == 0


def test_persistent_failure_falls_back_to_english_and_is_reported(repo, pot_v1):
    idx = pot_index()["Destroy %s targets"]
    provider = FakeProvider(always_faults={idx: "drop_placeholder"})
    run = _full(repo, pot_v1, provider, RunOptions(max_repair_rounds=2))
    assert run.status == "updated"                 # batch still imports
    assert [f.i for f in run.fallbacks] == [idx]
    assert "placeholders differ" in run.fallbacks[0].error
    assert run.repaired == 0
    assert sum(1 for call in provider.calls if idx in call) == 3  # initial + 2 repair rounds
    assert run.validation.errors == 0

    units = _units_by_msgid(repo)
    assert units["Destroy %s targets"]["msgstr"] == "Destroy %s targets"  # English kept, flagged
    # neighbours in the same chunk were translated normally
    assert units["Start Mission"]["msgstr"].startswith("【译文】")


def test_limit_produces_partial_run_then_rerun_completes(repo, pot_v1):
    run = _full(repo, pot_v1, options=RunOptions(limit=3))
    assert run.status == "partial"
    assert run.limit == 3
    assert run.translated == 3 and run.pending_after == 21
    assert run.chunks_run < run.chunks_planned
    assert run.validation.errors == 0
    assert (run.previous_version, run.translation_version) == ("v1.0.1", "2")
    assert run.dist_file and (repo / run.dist_file).is_file()

    units = _units_by_msgid(repo)
    assert sum(1 for u in units.values() if u["layer"] == "player" and not u["msgstr"].strip()) == 21

    # a second full run finishes the rest; already translated entries are kept, not retranslated
    run2 = _full(repo, pot_v1)
    assert run2.status == "updated"
    assert (run2.kept, run2.pending_before, run2.translated, run2.pending_after) == (3, 21, 21, 0)
    assert (run2.previous_version, run2.translation_version) == ("2", "3")
    assert run2.validation.errors == 0


def test_incremental_update_with_new_pot_translates_only_new_and_changed(repo, pot_v1, pot_v2):
    run1 = _full(repo, pot_v1)
    old_units = _units_by_msgid(repo)

    run2 = _full(repo, pot_v2, version="0.7.7")
    assert run2.status == "updated"
    assert (run2.pending_before, run2.translated, run2.pending_after) == (3, 3, 0)
    assert run2.kept == 22
    assert (run2.previous_version, run2.translation_version) == ("2", "3")
    assert run2.validation.errors == 0

    ws = load_workspace(repo, "zh_CN")
    assert ws.pot_path.read_bytes() == pot_v2.read_bytes()

    units = _units_by_msgid(repo)
    # unchanged msgids keep their previous translation verbatim
    assert units["Start Mission"]["msgstr"] == old_units["Start Mission"]["msgstr"]
    assert units["BETA incoming!"]["msgstr"] == old_units["BETA incoming!"]["msgstr"]
    # changed / added msgids are translated; removed ones disappear
    assert units["Settings Menu"]["msgstr"].startswith("【译文】")
    assert units["Confirm"]["msgstr"].startswith("【译文】")
    assert units["Cancel"]["msgstr"].startswith("【译文】")
    assert "Settings" not in units and "Resume" not in units
    assert run1.translation_version == "2"


def test_rerun_same_pot_is_up_to_date(repo, pot_v1):
    _full(repo, pot_v1)
    provider = FakeProvider()
    run = _full(repo, pot_v1, provider)
    assert run.status == "up_to_date"
    assert run.pending_before == 0 and run.pending_after == 0
    assert provider.calls == []
    assert run.translation_version == "2"  # unchanged
    assert run.dist_file is None


def test_chunk_provider_failure_does_not_sink_other_chunks(repo, pot_v1):
    provider = FakeProvider(garbage_on_first=True)
    run = _full(repo, pot_v1, provider, RunOptions(concurrency=1))
    assert run.status == "failed"
    assert len(run.failed_chunks) == 1
    failed = run.failed_chunks[0]
    assert "provider error" in (failed.error or "")
    first_count = failed.entries
    assert run.translated == 24 - first_count
    assert run.pending_after == first_count
    assert run.validation.errors == 0      # structurally fine, just incomplete
    assert run.fallbacks == []
    assert run.dist_file is not None       # partial output is still rendered for the draft PR


def test_retryable_provider_error_is_retried(repo, pot_v1):
    class FlakyProvider(FakeProvider):
        def __init__(self):
            super().__init__()
            self.failed = False

        def translate(self, request):
            if not self.failed:
                self.failed = True
                raise ProviderError("temporary outage", retryable=True)
            return super().translate(request)

    run = run_language(repo, "zh_CN", pot_v1, "0.7.6", FlakyProvider(), logger=QUIET, sleep=lambda _s: None)
    assert run.status == "updated"
    assert run.fallbacks == [] and run.validation.errors == 0


# -- whole-catalogue validation repair pass ----------------------------------

def _set_translations(repo, mapping, lang="zh_CN"):
    set_translations(load_workspace(repo, lang), mapping)


def _write_pot(path, msgids):
    po = polib.POFile(wrapwidth=0)
    po.metadata = {
        "Project-Id-Version": "Never Die in Vain (fixture)",
        "MIME-Version": "1.0",
        "Content-Type": "text/plain; charset=UTF-8",
        "Content-Transfer-Encoding": "8bit",
    }
    for n, msgid in enumerate(msgids):
        po.append(polib.POEntry(msgid=msgid, msgstr="", comment="interface",
                                occurrences=[("scripts/test.gd", str(n + 1))]))
    po.save(str(path))


class MappingProvider(FakeProvider):
    """FakeProvider that returns fixed translations for selected msgids."""

    def __init__(self, mapping):
        super().__init__()
        self.mapping = dict(mapping)

    def translate(self, request):
        resp = super().translate(request)
        for entry in request.entries:
            if entry["msgid"] in self.mapping:
                resp.translations[entry["i"]] = self.mapping[entry["msgid"]]
        return resp


def test_grammar_only_placeholder_classification():
    assert dropped_grammar_placeholders("Ask {them} out", "交際を申し込む") == ["{them}"]
    assert dropped_grammar_placeholders("{THEY} {HAS} AN ANSWER", "返事が出た") == ["{THEY}", "{HAS}"]
    assert dropped_grammar_placeholders(
        "{name} already gave you {their} answer. Fly with {them} first: {n} more sortie{s} together.",
        "{name} からはすでに答えをもらった。まずは一緒に飛ぶことだ。あと {n} 回、二人で出撃し、二人とも帰還する。",
    ) == ["{their}", "{them}", "{s}"]
    # data placeholders must never be waived, nor any %s: the game shows the English line without it
    assert dropped_grammar_placeholders("PACK %d%s", "包 %d") is None
    assert dropped_grammar_placeholders("%s WIN%s!", "%s の勝利！") is None
    assert dropped_grammar_placeholders("End it with {her}?", "関係を終わらせる？") is None  # a pilot's name
    assert dropped_grammar_placeholders("Destroy %s targets", "目标摧毁") is None
    assert dropped_grammar_placeholders("Destroy %s targets", "Destroy  targets") is None
    assert dropped_grammar_placeholders("Not now: {theyre} grieving (lost {who})", "今は無理：喪に服している") is None
    assert dropped_grammar_placeholders("%s, you're clear to engage.", "clear") is None
    assert dropped_grammar_placeholders("Destroy %s targets", "Destroy %s targets") is None


def test_index_validation_errors_accepts_indexed_and_old_lines():
    units = [
        {"i": 5, "msgid": "End it with {her}?", "layer": "player"},
        {"i": 9, "msgid": "Destroy %s targets", "layer": "player"},
        {"i": 1, "msgid": "Crash report saved.", "layer": "dev"},
    ]
    indexed, unattributed = index_validation_errors([
        "[5] placeholder mismatch: ['{her}'] vs [] :: 'End it with {her}?'",
        "placeholder mismatch: ['%s'] vs [] :: 'Destroy %s targets'",
        "output PO msgid list/order differs from the source POT",
    ], units)
    assert indexed == {5: ["placeholder mismatch: ['{her}'] vs [] :: 'End it with {her}?'"],
                       9: ["placeholder mismatch: ['%s'] vs [] :: 'Destroy %s targets'"]}
    assert unattributed == ["output PO msgid list/order differs from the source POT"]


def test_validation_pass_repairs_kept_entry(repo, pot_v1):
    idx = pot_index()["Destroy %s targets"]
    _full(repo, pot_v1)
    _set_translations(repo, {"Destroy %s targets": "【译文】Destroy targets"})

    provider = FakeProvider()
    run = _full(repo, pot_v1, provider)
    assert run.status == "updated"
    assert run.validation.errors == 0
    assert run.validation_repaired == 1
    assert run.fallbacks == []
    assert run.requests == 1
    assert any(idx in call for call in provider.calls)
    assert (run.previous_version, run.translation_version) == ("2", "3")
    assert run.dist_file and (repo / run.dist_file).is_file()
    units = _units_by_msgid(repo)
    assert "%s" in units["Destroy %s targets"]["msgstr"]


def test_validation_accepts_grammar_drops_and_falls_back_for_data(tmp_path, pot_v1):
    repo = make_repo(tmp_path)
    ws = load_workspace(repo, "zh_CN")
    msgids = [
        "Ask {them} out",
        "{name} already gave you {their} answer. Fly with {them} first: {n} more sortie{s} together.",
        "Destroy %s targets",
        "Start Mission",
    ]
    pot = tmp_path / "grammar.pot"
    _write_pot(pot, msgids)

    run1 = _full(repo, pot)
    assert run1.status == "updated" and run1.validation.errors == 0
    idx = {u["msgid"]: u["i"] for u in ws.units}

    broken = {
        "Ask {them} out": "申请交往",
        "{name} already gave you {their} answer. Fly with {them} first: {n} more sortie{s} together.":
            "{name} 已经给了你答案。先和对方一起飞：再一起出击 {n} 次，两个人都要回来。",
        "Destroy %s targets": "摧毁目标",
    }
    _set_translations(repo, broken)

    provider = MappingProvider(broken)
    run2 = _full(repo, pot, provider)
    assert run2.status == "updated"
    assert run2.validation.errors == 0
    # only the string that lost a data placeholder is sent back, once per repair round
    destroy = idx["Destroy %s targets"]
    assert provider.calls == [[destroy], [destroy]]
    assert [f.i for f in run2.fallbacks] == [destroy]
    assert "placeholder mismatch" in run2.fallbacks[0].error

    units = _units_by_msgid(repo)
    for msgid in list(broken)[:2]:
        assert units[msgid]["msgstr"] == broken[msgid]                    # natural translation kept
    assert units["Destroy %s targets"]["msgstr"] == "Destroy %s targets"  # English fallback
    report = (ws.root / "out" / "validate_report.txt").read_text(encoding="utf-8")
    assert report.count("English grammar placeholder dropped") == 2
    assert "### Entries that fell back to English" in render_report(run2)

    # a new POT that shifts every index neither re-flags those strings nor exempts others
    shifted = tmp_path / "shifted.pot"
    _write_pot(shifted, ["New first string", *msgids])
    again = MappingProvider(broken)
    run3 = _full(repo, shifted, again)
    assert run3.validation.errors == 0 and run3.fallbacks == []
    assert again.calls == [[0]]


def test_new_string_must_keep_grammar_placeholders(tmp_path):
    repo = make_repo(tmp_path)
    pot = tmp_path / "new.pot"
    _write_pot(pot, ["PACK %d%s"])
    provider = FakeProvider(faults={0: "drop_placeholder"})
    run = _full(repo, pot, provider)
    assert run.repaired == 1 and run.requests == 2
    dropped = MappingProvider({"PACK %d%s": "包 %d"})
    repo2 = make_repo(tmp_path / "other")
    assert _full(repo2, pot, dropped).fallbacks[0].msgid == "PACK %d%s"


def test_fix_request_may_keep_a_shipped_grammar_drop(tmp_path):
    repo = make_repo(tmp_path)
    pot = tmp_path / "fix.pot"
    _write_pot(pot, ["Ask {them} out", "PACK %d%s"])
    _full(repo, pot)
    _set_translations(repo, {"Ask {them} out": "申请交往"})
    _add_fix_request(repo, {"id": "ok", "msgid": "Ask {them} out", "translation": "约出来"})
    _add_fix_request(repo, {"id": "strict", "msgid": "PACK %d%s", "translation": "套装 %d"})
    run = _full(repo, pot)
    assert [f.id for f in run.fixes_applied] == ["ok"]
    assert [f.id for f in run.fixes_unresolved] == ["strict"]
    assert _units_by_msgid(repo)["Ask {them} out"]["msgstr"] == "约出来"


def test_slot_words_are_exported_and_their_slots_are_required(tmp_path):
    repo = make_repo(tmp_path)
    ws = load_workspace(repo, "zh_CN")
    pot = tmp_path / "slots.pot"
    _write_pot(pot, ["Ask {them} out"])
    _full(repo, pot)
    config = ws.root / "work" / "config.json"
    data = json.loads(config.read_text(encoding="utf-8"))
    data["slot_words"] = {"her": "她"}
    config.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    _set_translations(repo, {"Ask {them} out": "申请交往"})
    run = _full(repo, pot, MappingProvider({"Ask {them} out": "约{them}出来"}))

    assert run.validation.errors == 0 and run.validation_repaired == 1
    out = {e.msgid: e.msgstr for e in polib.pofile(str(ws.out_po))}
    assert out == {"Ask {them} out": "约{them}出来", "her": "她"}


def test_validation_repair_provider_error_fails_run(repo, pot_v1):
    idx = pot_index()["Destroy %s targets"]
    _full(repo, pot_v1)
    _set_translations(repo, {"Destroy %s targets": "【译文】Destroy targets"})

    class DownProvider(FakeProvider):
        def translate(self, request):
            raise ProviderError("endpoint down", retryable=False)

    run = _full(repo, pot_v1, DownProvider())
    assert run.status == "failed"
    assert "provider error during validation repair" in (run.error or "")
    assert run.fallbacks == []  # no fallback applied on an outage
    assert run.validation.errors >= 1
    units = _units_by_msgid(repo)
    assert units["Destroy %s targets"]["msgstr"] == "【译文】Destroy targets"  # untouched, no silent English
    assert idx == pot_index()["Destroy %s targets"]


# -- fix requests ------------------------------------------------------------

def _add_fix_request(repo, request, lang="zh_CN"):
    ws = load_workspace(repo, lang)
    requests = ws.load_fix_requests()
    request.setdefault("status", "open")
    requests.append(request)
    ws.save_fix_requests(requests)


def test_explicit_fix_request_updates_existing_entry_without_model_call(repo, pot_v1):
    _full(repo, pot_v1)
    old = _units_by_msgid(repo)["Start Mission"]["msgstr"]
    _add_fix_request(repo, {"id": "fix-1", "msgid": "Start Mission", "problem": "wrong tone",
                            "translation": "【修正】Start Mission"})
    provider = FakeProvider()
    run = _full(repo, pot_v1, provider)
    assert run.status == "updated"
    assert provider.calls == [] and run.requests == 0
    assert [(f.id, f.i, f.source, f.origin) for f in run.fixes_applied] == [
        ("fix-1", pot_index()["Start Mission"], "explicit", "file")
    ]
    assert run.fixes_unresolved == []
    assert (run.fixes_applied[0].old, run.fixes_applied[0].new) == (old, "【修正】Start Mission")
    assert (run.pending_before, run.pending_after) == (0, 0)
    assert (run.previous_version, run.translation_version) == ("2", "3")
    assert run.dist_file and (repo / run.dist_file).is_file()
    assert _units_by_msgid(repo)["Start Mission"]["msgstr"] == "【修正】Start Mission"
    saved = load_workspace(repo, "zh_CN").load_fix_requests()
    assert (saved[0]["status"], saved[0]["applied_version"], saved[0]["applied_by"]) == ("applied", "3", "explicit")
    body = render_report(run)
    assert "### Fix requests" in body and "fix-1" in body and "【修正】Start Mission" in body
    assert "| Fix requests applied | 1 |" in body and "| Fix requests unresolved | 0 |" in body
    # an applied request is not re-applied on the next run
    again = _full(repo, pot_v1, FakeProvider())
    assert again.status == "up_to_date" and again.fixes_applied == []


def test_model_fix_request_uses_previous_translation_and_problem(repo, pot_v1):
    _full(repo, pot_v1)
    idx = pot_index()["Destroy %s targets"]
    old = _units_by_msgid(repo)["Destroy %s targets"]["msgstr"]
    _add_fix_request(repo, {"id": "fix-2", "msgid": "Destroy %s targets", "problem": "sounds awkward"})

    class CapturingMappingProvider(MappingProvider):
        def __init__(self):
            super().__init__({"Destroy %s targets": "【修改】摧毁 %s 目标"})
            self.requests = []

        def translate(self, request):
            self.requests.append(request)
            return super().translate(request)

    provider = CapturingMappingProvider()
    run = _full(repo, pot_v1, provider)
    assert run.status == "updated" and run.requests == 1
    assert len(provider.requests) == 1
    entry = provider.requests[0].entries[0]
    assert entry["i"] == idx
    assert entry["previous_translation"] == old and entry["problem"] == "sounds awkward"
    assert '"problem": "sounds awkward"' in provider.requests[0].user
    assert run.fixes_applied[0].source == "model" and run.fixes_applied[0].new == "【修改】摧毁 %s 目标"
    assert _units_by_msgid(repo)["Destroy %s targets"]["msgstr"] == "【修改】摧毁 %s 目标"
    saved = load_workspace(repo, "zh_CN").load_fix_requests()[0]
    assert (saved["status"], saved["applied_by"], saved["applied_version"]) == ("applied", "model", "3")


def test_explicit_fix_validation_failure_keeps_old_and_marks_unresolved(repo, pot_v1):
    _full(repo, pot_v1)
    old = _units_by_msgid(repo)["Destroy %s targets"]["msgstr"]
    _add_fix_request(repo, {"id": "fix-bad", "msgid": "Destroy %s targets",
                            "translation": "【坏】Destroy targets"})
    provider = FakeProvider()
    run = _full(repo, pot_v1, provider)
    assert run.status == "failed"
    assert run.fixes_applied == [] and len(run.fixes_unresolved) == 1
    assert run.fixes_unresolved[0].id == "fix-bad" and "placeholder" in run.fixes_unresolved[0].error
    assert provider.calls == []
    assert _units_by_msgid(repo)["Destroy %s targets"]["msgstr"] == old
    saved = load_workspace(repo, "zh_CN").load_fix_requests()[0]
    assert saved["status"] == "open" and "placeholder" in saved["error"]
    assert run.translation_version == "2" and run.dist_file is None
    assert "Unresolved (the previous translation was kept)" in render_report(run)


def test_model_fix_retries_then_reports_unresolved(repo, pot_v1):
    _full(repo, pot_v1)
    idx = pot_index()["Destroy %s targets"]
    old = _units_by_msgid(repo)["Destroy %s targets"]["msgstr"]
    _add_fix_request(repo, {"id": "fix-bad-model", "msgid": "Destroy %s targets", "problem": "looks wrong"})
    provider = FakeProvider(always_faults={idx: "drop_placeholder"})
    run = _full(repo, pot_v1, provider)
    assert run.status == "failed"
    assert run.fixes_applied == [] and len(run.fixes_unresolved) == 1
    assert "placeholder" in run.fixes_unresolved[0].error
    assert run.requests == 2                      # initial model attempt + one validator-feedback retry
    assert _units_by_msgid(repo)["Destroy %s targets"]["msgstr"] == old
    saved = load_workspace(repo, "zh_CN").load_fix_requests()[0]
    assert saved["status"] == "open" and "placeholder" in saved["error"]


def test_provider_error_during_fix_request_fails_without_losing_old_translation(repo, pot_v1):
    _full(repo, pot_v1)
    old = _units_by_msgid(repo)["Start Mission"]["msgstr"]
    _add_fix_request(repo, {"id": "fix-down", "msgid": "Start Mission", "problem": "looks wrong"})

    class DownProvider(FakeProvider):
        def translate(self, request):
            raise ProviderError("endpoint down", retryable=False)

    run = _full(repo, pot_v1, DownProvider())
    assert run.status == "failed"
    assert "provider error during fix request" in (run.error or "")
    assert run.fixes_applied == [] and len(run.fixes_unresolved) == 1
    assert _units_by_msgid(repo)["Start Mission"]["msgstr"] == old
    saved = load_workspace(repo, "zh_CN").load_fix_requests()[0]
    assert saved["status"] == "open" and "provider error" in saved["error"]


def test_multiple_fix_requests_apply_clean_ones_and_fail_if_one_unresolved(repo, pot_v1):
    _full(repo, pot_v1)
    old_bad = _units_by_msgid(repo)["Destroy %s targets"]["msgstr"]
    _add_fix_request(repo, {"id": "good", "msgid": "Start Mission", "translation": "【修正】Start Mission"})
    _add_fix_request(repo, {"id": "bad", "msgid": "Destroy %s targets", "translation": "【坏】Destroy targets"})
    run = _full(repo, pot_v1, FakeProvider())
    assert run.status == "failed"
    assert [f.id for f in run.fixes_applied] == ["good"]
    assert [f.id for f in run.fixes_unresolved] == ["bad"]
    units = _units_by_msgid(repo)
    assert units["Start Mission"]["msgstr"] == "【修正】Start Mission"
    assert units["Destroy %s targets"]["msgstr"] == old_bad
    saved = {r["id"]: r for r in load_workspace(repo, "zh_CN").load_fix_requests()}
    assert saved["good"]["status"] == "applied" and saved["good"]["applied_version"] == "3"
    assert saved["bad"]["status"] == "open" and "placeholder" in saved["bad"]["error"]
    assert (run.previous_version, run.translation_version) == ("2", "3")


def test_inline_fix_request_applies_without_touching_fix_requests_file(repo, pot_v1):
    _full(repo, pot_v1)
    run = _full(repo, pot_v1, FakeProvider(), RunOptions(
        fix_msgid="Start Mission", fix_translation="【内联】Start Mission"))
    assert run.status == "updated"
    assert [(f.id, f.origin, f.source) for f in run.fixes_applied] == [("inline", "inline", "explicit")]
    assert _units_by_msgid(repo)["Start Mission"]["msgstr"] == "【内联】Start Mission"
    ws = load_workspace(repo, "zh_CN")
    assert not ws.fix_requests_path.exists()
    assert run.translation_version == "3"
    body = render_report(run)
    assert "`inline` (inline, explicit)" in body


def test_unknown_msgid_fix_request_is_unresolved(repo, pot_v1):
    _full(repo, pot_v1)
    _add_fix_request(repo, {"id": "missing", "msgid": "No such string", "problem": "looks wrong"})
    run = _full(repo, pot_v1, FakeProvider())
    assert run.status == "failed" and run.fixes_applied == []
    assert "not found" in run.fixes_unresolved[0].error
    saved = load_workspace(repo, "zh_CN").load_fix_requests()[0]
    assert saved["status"] == "open" and "not found" in saved["error"]


# -- committed state, resuming an open PR, reworded strings -------------------

def _only_committed(repo, lang="zh_CN"):
    """Leave what a fresh checkout has: no scratch files."""
    root = load_workspace(repo, lang).root
    for name in ("data", "work/chunks", "work/maps", "work/translations", "dist"):
        shutil.rmtree(root / name, ignore_errors=True)
    for path in [root / "work" / "units.json", *(root / "out").glob("*_report.txt")]:
        path.unlink(missing_ok=True)


def _resume_from(repo):
    ws = load_workspace(repo, "zh_CN")
    return Resume(ws.out_po.read_text(encoding="utf-8"), ws.load_fix_requests())


def test_next_run_needs_only_the_committed_catalogue(repo, pot_v1, pot_v2):
    _full(repo, pot_v1)
    before = {k: u["msgstr"] for k, u in _units_by_msgid(repo).items()}
    _only_committed(repo)
    run = _full(repo, pot_v2, version="0.7.7")
    assert (run.kept, run.pending_before) == (22, 3)
    after = {k: u["msgstr"] for k, u in _units_by_msgid(repo).items()}
    assert all(after[k] == v for k, v in before.items() if k in after)


def test_resume_keeps_open_pr_work_and_makes_no_model_call(repo, pot_v1, pot_v2, tmp_path):
    _full(repo, pot_v1)
    pr = tmp_path / "pr"
    shutil.copytree(repo, pr)
    _full(pr, pot_v2, version="0.7.7")
    _full(pr, pot_v2, options=RunOptions(fix_msgid="Start Mission", fix_translation="【内联】Start Mission"))
    pr_text = {k: u["msgstr"] for k, u in _units_by_msgid(pr).items()}

    provider = FakeProvider()
    run = run_language(repo, "zh_CN", pot_v2, "0.7.7", provider,
                       RunOptions(fix_msgid="Confirm", fix_translation="【修正】Confirm"),
                       logger=QUIET, resume=_resume_from(pr))
    assert provider.calls == []
    assert run.status == "updated" and run.resumed == 4      # 3 new strings + the inline fix
    text = {k: u["msgstr"] for k, u in _units_by_msgid(repo).items()}
    assert text == {**pr_text, "Confirm": "【修正】Confirm"}


def test_resume_does_not_rerun_a_fix_the_open_pr_already_applied(repo, pot_v1, tmp_path):
    _full(repo, pot_v1)
    _add_fix_request(repo, {"id": "a", "msgid": "Start Mission", "problem": "wrong tone"})
    pr = tmp_path / "pr"
    shutil.copytree(repo, pr)
    _full(pr, pot_v1, MappingProvider({"Start Mission": "【修改】开始任务"}))
    _add_fix_request(repo, {"id": "b", "msgid": "BETA incoming!", "translation": "【修正】BETA incoming!"})

    provider = FakeProvider()
    run = run_language(repo, "zh_CN", pot_v1, "0.7.6", provider, logger=QUIET, resume=_resume_from(pr))
    assert provider.calls == [] and [f.id for f in run.fixes_applied] == ["b"]
    assert _units_by_msgid(repo)["Start Mission"]["msgstr"] == "【修改】开始任务"
    assert {r["status"] for r in load_workspace(repo, "zh_CN").load_fix_requests()} == {"applied"}


def test_reworded_strings_are_reported_and_hinted_only_on_request(tmp_path):
    old, new = "Where the mission's waves form up.", "Where the BETA waves form up."
    pots = [tmp_path / "a.pot", tmp_path / "b.pot"]
    _write_pot(pots[0], [old, "Start Mission"])
    _write_pot(pots[1], [new, "Start Mission", "Completely different text"])

    class Capture(FakeProvider):
        def translate(self, request):
            self.user = request.user
            return super().translate(request)

    prompts = {}
    for hints in (False, True):
        repo = make_repo(tmp_path / str(hints))
        _full(repo, pots[0])
        _add_fix_request(repo, {"id": "x", "msgid": old, "translation": "【手工】波次集结处"})
        _full(repo, pots[0])
        provider = Capture()
        run = _full(repo, pots[1], provider, RunOptions(reword_hints=hints))
        assert [(r.msgid, r.old_msgid, r.old_translation, r.hotfixed) for r in run.reworded] == [
            (new, old, "【手工】波次集结处", True)]
        assert "**hotfixed earlier**" in render_report(run)
        assert _units_by_msgid(repo)[new]["msgstr"].startswith("【译文】")   # never copied automatically
        prompts[hints] = provider.user
    assert "【手工】波次集结处" in prompts[True] and "reworded_from" in prompts[True]
    assert "reworded" not in prompts[False] and old not in prompts[False]


def test_batches_of_one_chunk_run_in_parallel_within_the_limit(tmp_path):
    repo = make_repo(tmp_path)
    ws = load_workspace(repo, "zh_CN")
    cfg = ws.config
    cfg["chunk_targets"] = {}
    ws.save_config(cfg)
    pot = tmp_path / "many.pot"
    _write_pot(pot, [f"String number {n}" for n in range(12)])

    class Meter(FakeProvider):
        def __init__(self):
            super().__init__()
            self.both, self.lock, self.active, self.peak = threading.Barrier(2, timeout=20), threading.Lock(), 0, 0

        def translate(self, request):
            with self.lock:
                self.active += 1
                self.peak = max(self.peak, self.active)
            self.both.wait()     # deadlocks (and fails) unless two batches are in flight together
            with self.lock:
                self.active -= 1
            return super().translate(request)

    provider = Meter()
    run = _full(repo, pot, provider, RunOptions(concurrency=2, max_batch_entries=2))
    assert run.chunks_planned == 1 and run.requests == 6
    assert run.status == "updated" and provider.peak == 2


def test_duplicate_pot_msgid_is_merged_into_one_unit(tmp_path):
    repo = make_repo(tmp_path)
    po = polib.POFile(wrapwidth=0)
    po.metadata = {
        "Project-Id-Version": "Never Die in Vain (fixture)",
        "MIME-Version": "1.0",
        "Content-Type": "text/plain; charset=UTF-8",
        "Content-Transfer-Encoding": "8bit",
    }
    po.append(polib.POEntry(msgid="Start Mission", msgstr="", comment="interface",
                            occurrences=[("scripts/menu.gd", "")]))
    po.append(polib.POEntry(msgid="FACE", msgstr="", comment="interface\nBrush face of the armour.",
                            occurrences=[("scripts/paint_editor.gd", "")]))
    po.append(polib.POEntry(msgid="FACE", msgstr="", comment="interface",
                            occurrences=[("scripts/pilot_enlist.gd", ""), ("scripts/room3d.gd", "")]))
    pot = tmp_path / "dup.pot"
    po.save(str(pot))

    run = _full(repo, pot)
    assert run.status == "updated" and run.validation.errors == 0
    units = _units_by_msgid(repo)
    assert len(units) == 2
    assert {r["file"] for r in units["FACE"]["refs"]} == {
        "scripts/paint_editor.gd", "scripts/pilot_enlist.gd", "scripts/room3d.gd"}
    assert "Brush face of the armour." in units["FACE"]["comment"]
    export = polib.pofile(str(load_workspace(repo, "zh_CN").out_po))
    faces = [e for e in export if e.msgid == "FACE"]
    assert len(faces) == 2 and faces[0].msgstr == faces[1].msgstr == units["FACE"]["msgstr"]


def test_plural_entries_round_trip_and_keep_translations(tmp_path):
    repo = make_repo(tmp_path)
    ws = load_workspace(repo, "zh_CN")
    cfg = ws.config
    cfg["plural_forms"] = {"nplurals": 2, "plural": "(n != 1)"}
    ws.save_config(cfg)

    po = polib.POFile(wrapwidth=0)
    po.metadata = {
        "Project-Id-Version": "Never Die in Vain (fixture)",
        "MIME-Version": "1.0",
        "Content-Type": "text/plain; charset=UTF-8",
        "Content-Transfer-Encoding": "8bit",
        "Plural-Forms": "nplurals=INTEGER; plural=EXPRESSION;",
    }
    po.append(polib.POEntry(msgid="Start Mission", msgstr="", comment="interface",
                            occurrences=[("scripts/menu.gd", "")]))
    po.append(polib.POEntry(msgid="%d message left", msgid_plural="%d messages left", msgstr="",
                            msgstr_plural={"0": "", "1": ""}, comment="interface",
                            occurrences=[("scripts/inbox.gd", "")]))
    pot = tmp_path / "plural.pot"
    po.save(str(pot))

    run = _full(repo, pot)
    assert run.status == "updated" and run.validation.errors == 0
    units = _units_by_msgid(repo)
    assert units["%d message left"]["msgid_plural"] == "%d messages left"
    assert len(units["%d message left"]["msgstr_plural"]) == 2
    assert all(x and "%d" in x for x in units["%d message left"]["msgstr_plural"])

    export = polib.pofile(str(ws.out_po))
    assert export.metadata["Plural-Forms"] == "nplurals=2; plural=(n != 1);"
    entry = next(e for e in export if e.msgid == "%d message left")
    assert entry.msgstr_plural == {0: units["%d message left"]["msgstr_plural"][0],
                                   1: units["%d message left"]["msgstr_plural"][1]}
    assert entry.msgstr_plural[0] != entry.msgstr_plural[1]

    # A later run on the same POT keeps both plural forms (not retranslated).
    provider = FakeProvider()
    run2 = _full(repo, pot, provider)
    assert run2.status == "up_to_date" and provider.calls == []
    assert _units_by_msgid(repo)["%d message left"]["msgstr_plural"] == units["%d message left"]["msgstr_plural"]


def test_japanese_run_takes_the_game_line_over_the_model(tmp_path):
    repo = make_repo(tmp_path, lang="ja")
    ws = load_workspace(repo, "ja")
    cfg = ws.config
    cfg.update(lang="ja", output="out/ja.po", game_japanese=True)
    ws.save_config(cfg)
    pot = tmp_path / "game_ja.pot"
    pot.write_text(
        'msgid ""\nmsgstr ""\n"Content-Type: text/plain; charset=UTF-8\\n"\n\n'
        '#. radio. Speaker: S2\n#. Japanese in the game: 下がれ。\nmsgid "Fall back."\nmsgstr ""\n',
        encoding="utf-8",
    )

    run = run_language(repo, "ja", pot, "1.0", FakeProvider(), None, logger=QUIET)

    assert run.status == "updated"
    assert run.game_synced == 1
    assert polib.pofile(str(ws.out_po)).find("Fall back.").msgstr == "下がれ。"
