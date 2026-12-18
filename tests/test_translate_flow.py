from __future__ import annotations

import polib

from runner.providers import FakeProvider, ProviderError
from runner.translate import (
    RunOptions,
    parse_import_errors,
    run_language,
    select_chunks,
)
from runner.workspace import load_workspace

from conftest import pot_index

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
    assert (run.previous_version, run.translation_version) == ("v1.0.1", "v1.0.2")
    assert run.model == "fake-model" and run.provider == "fake"
    assert run.kept == 0

    ws = load_workspace(repo, "zh_CN")
    assert ws.config["translation_version"] == "v1.0.2"
    assert run.dist_file == "ndiv_translation_zh_CN/dist/简体中文_v1.0.2.po"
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
    assert (run.previous_version, run.translation_version) == ("v1.0.1", "v1.0.2")
    assert run.dist_file and (repo / run.dist_file).is_file()

    units = _units_by_msgid(repo)
    assert sum(1 for u in units.values() if u["layer"] == "player" and not u["msgstr"].strip()) == 21

    # a second full run finishes the rest; already translated entries are kept, not retranslated
    run2 = _full(repo, pot_v1)
    assert run2.status == "updated"
    assert (run2.kept, run2.pending_before, run2.translated, run2.pending_after) == (3, 21, 21, 0)
    assert (run2.previous_version, run2.translation_version) == ("v1.0.2", "v1.0.3")
    assert run2.validation.errors == 0


def test_incremental_update_with_new_pot_translates_only_new_and_changed(repo, pot_v1, pot_v2):
    run1 = _full(repo, pot_v1)
    old_units = _units_by_msgid(repo)

    run2 = _full(repo, pot_v2, version="0.7.7")
    assert run2.status == "updated"
    assert (run2.pending_before, run2.translated, run2.pending_after) == (3, 3, 0)
    assert run2.kept == 22
    assert (run2.previous_version, run2.translation_version) == ("v1.0.2", "v1.0.3")
    assert run2.validation.errors == 0

    ws = load_workspace(repo, "zh_CN")
    archived = list((ws.root / "data" / "archive").glob("ndiv-*.pot"))
    assert len(archived) == 1
    assert archived[0].read_bytes() == pot_v1.read_bytes()

    units = _units_by_msgid(repo)
    # unchanged msgids keep their previous translation verbatim
    assert units["Start Mission"]["msgstr"] == old_units["Start Mission"]["msgstr"]
    assert units["BETA incoming!"]["msgstr"] == old_units["BETA incoming!"]["msgstr"]
    # changed / added msgids are translated; removed ones disappear
    assert units["Settings Menu"]["msgstr"].startswith("【译文】")
    assert units["Confirm"]["msgstr"].startswith("【译文】")
    assert units["Cancel"]["msgstr"].startswith("【译文】")
    assert "Settings" not in units and "Resume" not in units
    assert run1.translation_version == "v1.0.2"


def test_rerun_same_pot_is_up_to_date(repo, pot_v1):
    _full(repo, pot_v1)
    provider = FakeProvider()
    run = _full(repo, pot_v1, provider)
    assert run.status == "up_to_date"
    assert run.pending_before == 0 and run.pending_after == 0
    assert provider.calls == []
    assert run.translation_version == "v1.0.2"  # unchanged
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
