"""Translate one language workspace: build -> chunks -> LLM -> validate -> export."""
from __future__ import annotations

import re
import shutil
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path

from .batching import DEFAULT_MAX_BATCH_CHARS, DEFAULT_MAX_BATCH_ENTRIES, make_batches
from .models import (
    ChunkOutcome,
    ConsistencyReport,
    Fallback,
    FixApplied,
    FixUnresolved,
    LanguageRun,
    Reworded,
    ValidationReport,
)
from .plurals import english_forms
from .pot import bump_version, version_to_int
from .prompt import build_static_prompt, build_user_prompt
from .providers.base import Provider, ProviderError, TranslationRequest, TranslationResponse
from .publish import Resume
from .workspace import (
    CliError,
    Workspace,
    install_pot,
    load_workspace,
    pending_units,
    read_json,
    write_json,
)

IMPORT_ERR_RE = re.compile(r"^\s+\[(\d+)\]\s+(.+)$")
INDEXED_ERROR_RE = re.compile(r"^\[(\d+)\]\s+(.+)$")
VERSION_SUFFIX_RE = re.compile(r"_v?(\d+(?:\.\d+){0,2})\.po$")
KEPT_RE = re.compile(r"kept (\d+) translations")
RESUMED_RE = re.compile(r"resumed from overlay: (\d+)")
GAME_JA_SYNCED_RE = re.compile(r"game-ja: (\d+) updated")
VALIDATION_FIRST_RE = re.compile(r"player-facing: (\d+) / (\d+) translated; left English by design: (\d+)")
VALIDATION_SECOND_RE = re.compile(r"errors: (\d+)\s+warnings: (\d+)")


@dataclass
class RunOptions:
    limit: int | None = None
    max_repair_rounds: int = 3
    validation_repair_rounds: int = 2
    max_batch_entries: int = DEFAULT_MAX_BATCH_ENTRIES
    max_batch_chars: int = DEFAULT_MAX_BATCH_CHARS
    concurrency: int = 3
    dry_run: bool = False
    translation_version: str | None = None
    fix_msgid: str | None = None
    fix_problem: str = ""
    fix_translation: str | None = None
    reword_hints: bool = False


def _request(provider: Provider, entries: list[dict], system: str, sleep=time.sleep, attempts: int = 3):
    request = TranslationRequest(system=system, user=build_user_prompt(entries), entries=entries)
    last: ProviderError | None = None
    for attempt in range(attempts):
        try:
            return provider.translate(request)
        except ProviderError as exc:
            last = exc
            if not exc.retryable or attempt == attempts - 1:
                break
            sleep(min(2 ** attempt, 8))
    assert last is not None
    raise last


def _valid_value(value) -> bool:
    """A model translation is a non-empty string or a non-empty list of strings (plural forms)."""
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, list):
        return bool(value) and all(isinstance(x, str) and x.strip() for x in value)
    return False


def _display(value) -> str:
    if isinstance(value, list):
        return " / ".join(str(x) for x in value)
    return str(value or "")


def _count(target: ChunkOutcome | LanguageRun, response: TranslationResponse) -> None:
    target.requests += 1
    target.tokens_in += response.input_tokens
    target.tokens_out += response.output_tokens
    target.tokens_cached += response.cached_tokens
    target.tokens_reasoning += response.reasoning_tokens


def parse_import_errors(stdout: str) -> dict[int, str]:
    errors: dict[int, str] = {}
    for line in stdout.splitlines():
        m = IMPORT_ERR_RE.match(line)
        if m:
            errors[int(m.group(1))] = m.group(2).strip()
    return errors


def read_manifest_names(manifest: Path) -> list[str]:
    lines = Path(manifest).read_text(encoding="utf-8").splitlines()[1:]
    return [line.split("\t")[0] for line in lines if line.strip()]


def validate_requested_version(ws: Workspace, previous_version: str, requested: str) -> str:
    """Validate a manual translation_version override and return its canonical integer form.

    Overrides must be plain integers and strictly greater than every version already
    recorded in the config, dist/*.po or releases/*.po. Legacy X.Y.Z labels and lower or
    equal integers are rejected instead of silently breaking the version sequence.
    """
    next_version = int(next_translation_version(ws, previous_version))
    text = str(requested).strip()
    if not re.fullmatch(r"(?:0|[1-9]\d*)", text):
        raise ValueError(
            f"translation_version {requested!r} must be a plain integer; next free integer is {next_version}"
        )
    value = int(text)
    if value < next_version:
        raise ValueError(
            f"translation_version {requested!r} is not strictly increasing: "
            f"next free integer is {next_version}"
        )
    return str(value)


def next_translation_version(ws: Workspace, previous_version: str) -> str:
    """Next strictly increasing integer version, looking at existing deliverables too.

    The config's translation_version is the baseline; any numeric or legacy version
    found in dist/*.po or releases/*.po raises the baseline so a new output can never
    reuse or go below a version already shipped in this workspace.
    """
    best, best_n = previous_version, version_to_int(previous_version)
    for folder in (ws.root / "dist", ws.root / "releases"):
        if not folder.is_dir():
            continue
        for path in folder.glob("*.po"):
            m = VERSION_SUFFIX_RE.search(path.name)
            if not m:
                continue
            try:
                n = version_to_int(m.group(1))
            except ValueError:
                continue
            if n > best_n:
                best, best_n = m.group(1), n
    return bump_version(best)


def select_chunks(chunks: list[dict], limit: int | None) -> list[dict]:
    """All chunks, or whole chunks from the start up to `limit` entries (at least one)."""
    if limit is None:
        return list(chunks)
    if limit < 1:
        raise ValueError("limit must be >= 1")
    selected: list[dict] = []
    total = 0
    for chunk in chunks:
        count = int(chunk.get("count", len(chunk.get("entries", []))))
        if selected and total + count > limit:
            break
        selected.append(chunk)
        total += count
        if total >= limit:
            break
    return selected


def parse_validation(report_path: Path) -> ValidationReport:
    rep = ValidationReport()
    if not report_path.exists():
        return rep
    lines = report_path.read_text(encoding="utf-8").splitlines()
    if lines:
        m = VALIDATION_FIRST_RE.search(lines[0])
        if m:
            rep.player_done, rep.player_total, rep.non_player = (int(g) for g in m.groups())
    if len(lines) > 1:
        m = VALIDATION_SECOND_RE.search(lines[1])
        if m:
            rep.errors, rep.warnings = int(m.group(1)), int(m.group(2))
    rep.error_lines = [line[len("ERROR "):] for line in lines if line.startswith("ERROR ")]
    return rep


def index_validation_errors(error_lines: list[str], units: list[dict]) -> tuple[dict[int, list[str]], list[str]]:
    """Group validation error messages by entry index.

    Validator errors start with "[<i>] ". Lines without an index are matched back to a
    unit through the msgid snippet they append. Returns ({index: [messages]},
    unattributed_lines).
    """
    players = [u for u in units if u.get("layer") == "player"]
    by_i = {u["i"]: u for u in players}
    indexed: dict[int, list[str]] = {}
    unattributed: list[str] = []
    for line in error_lines:
        m = INDEXED_ERROR_RE.match(line)
        if m:
            idx = int(m.group(1))
            if idx in by_i:
                indexed.setdefault(idx, []).append(m.group(2))
            else:
                unattributed.append(line)
            continue
        candidates = [
            u["i"] for u in players
            if repr(u["msgid"][:60]) in line or repr(u["msgid"][:70]) in line
        ]
        if len(candidates) == 1:
            indexed.setdefault(candidates[0], []).append(line)
        else:
            unattributed.append(line)
    return indexed, unattributed


def _run_validate(ws: Workspace, complete: bool) -> ValidationReport:
    ws.cli("validate", *(["--complete"] if complete else []), check=False)
    return parse_validation(ws.root / "out" / "validate_report.txt")


def _repair_validation_errors(
    ws: Workspace,
    run: LanguageRun,
    provider: Provider,
    system: str,
    opts: RunOptions,
    logger=print,
    sleep=time.sleep,
) -> bool:
    """Repair entries flagged by the workspace validator (kept or just translated).

    1. Flagged entries go back to the model (with their previous translation and the
       validator message), through repair-map, for up to `validation_repair_rounds`.
    2. Whatever still fails falls back to the English source so the run can finish; those
       entries are listed in the report for a human.

    Returns True when translated text was changed.
    """
    complete = opts.limit is None
    changed = False
    model_fixed: set[int] = set()
    rounds = 0

    def read_errors():
        units = ws.units
        by_i = {u["i"]: u for u in units if u.get("layer") == "player"}
        entry_errors, unattributed = index_validation_errors(run.validation.error_lines, units)
        return by_i, entry_errors, unattributed

    # 1. Send every flagged entry back to the model with validator feedback.
    while rounds < opts.validation_repair_rounds and run.validation and run.validation.errors:
        by_i, entry_errors, _unattributed = read_errors()
        targets = [idx for idx in sorted(entry_errors) if idx in by_i]
        if not targets:
            break
        entries = []
        for idx in targets:
            u = by_i[idx]
            previous = u.get("msgstr_plural") if u.get("msgid_plural") else u.get("msgstr", "")
            entry = {
                "i": idx,
                "msgid": u["msgid"],
                "previous_translation": previous,
                "problem": "; ".join(entry_errors[idx]),
            }
            for key in ("msgid_plural", "plural_forms", "main", "comment"):
                if u.get(key):
                    entry[key] = u[key]
            entries.append(entry)

        results: dict[int, str | list[str]] = {}
        try:
            for batch in make_batches(entries, opts.max_batch_entries, opts.max_batch_chars):
                response = _request(provider, batch, system, sleep=sleep)
                _count(run, response)
                for entry in batch:
                    text = response.translations.get(entry["i"])
                    if _valid_value(text):
                        results[entry["i"]] = text
        except ProviderError as exc:
            run.error = f"provider error during validation repair: {exc}"
            return changed

        rounds += 1
        applied: set[int] = set()
        if results:
            map_path = ws.work / "maps" / "validation_repair.json"
            write_json(map_path, {str(i): results[i] for i in sorted(results)})
            res = ws.cli("repair-map", str(map_path), check=False)
            rejected = set(parse_import_errors(res.stdout))
            if res.returncode != 0 and not rejected:
                logger(f"[{ws.lang}] validation repair: repair-map failed: {res.output[:300]}")
            else:
                applied = set(results) - rejected
        if applied:
            changed = True
            logger(f"[{ws.lang}] validation repair round {rounds}: {len(applied)}/{len(results)} entries updated")
            ws.cli("export")
            run.validation = _run_validate(ws, complete)
            remaining, _ = index_validation_errors(run.validation.error_lines, ws.units)
            new_fixed = {idx for idx in applied if idx not in remaining}
            model_fixed.update(new_fixed)
            run.validation_repaired += len(new_fixed)
        else:
            logger(f"[{ws.lang}] validation repair round {rounds}: no entries accepted ({len(results)} proposed)")

    if run.error or not run.validation or not run.validation.errors:
        return changed

    # 2. Fall back to English for whatever is left.
    by_i, entry_errors, unattributed = read_errors()
    if unattributed:
        logger(f"[{ws.lang}] {len(unattributed)} validation error(s) are not tied to a single entry; "
               "they cannot be auto-repaired")
    fallback_errors: dict[int, str] = {}
    for idx in sorted(entry_errors):
        u = by_i.get(idx)
        if u is None:
            continue
        fallback_errors[idx] = "; ".join(entry_errors[idx])

    fallback_applied: set[int] = set()
    if fallback_errors:
        map_path = ws.work / "maps" / "validation_repair.json"
        write_json(map_path, {str(i): english_forms(by_i[i]) for i in sorted(fallback_errors)})
        res = ws.cli("repair-map", str(map_path), check=False)
        rejected = set(parse_import_errors(res.stdout))
        if res.returncode == 0 or rejected:
            fallback_applied = set(fallback_errors) - rejected
        for idx in sorted(fallback_applied):
            u = by_i[idx]
            run.fallbacks.append(Fallback(i=idx, msgid=u["msgid"], error=fallback_errors[idx]))
        if rejected:
            logger(f"[{ws.lang}] could not fall back to English for {len(rejected)} entry(ies): {sorted(rejected)}")
        logger(f"[{ws.lang}] fell back to English for {len(fallback_applied)} entry(ies) that could not be repaired")
        changed = changed or bool(fallback_applied)

    if fallback_applied:
        ws.cli("export")
        run.validation = _run_validate(ws, complete)
    return changed


def _apply_repair_map(ws: Workspace, mapping: dict[int, str]) -> tuple[set[int], dict[int, str]]:
    """Apply {index: translation} through repair-map; return (applied indices, {index: error})."""
    map_path = ws.work / "maps" / "validation_repair.json"
    write_json(map_path, {str(i): mapping[i] for i in sorted(mapping)})
    res = ws.cli("repair-map", str(map_path), check=False)
    rejected = parse_import_errors(res.stdout)
    if res.returncode != 0 and not rejected:
        msg = f"repair-map failed: {res.output[:300]}"
        rejected = {i: msg for i in mapping}
    return set(mapping) - set(rejected), rejected


def _apply_fix_requests(
    ws: Workspace,
    run: LanguageRun,
    provider: Provider,
    system: str,
    opts: RunOptions,
    logger=print,
    sleep=time.sleep,
) -> None:
    """Apply open file fix requests and an optional inline fix request.

    Explicit corrections go straight through repair-map (so the validator still checks
    them). A request with only a `problem` asks the model for a corrected translation,
    retrying with validator feedback like the chunk repair loop. A fix that cannot be
    applied leaves the old translation untouched and is reported as unresolved.
    """
    file_requests = ws.load_fix_requests()
    work: list[tuple[dict, str, int | None]] = []
    for ridx, req in enumerate(file_requests):
        if str(req.get("status", "open")) == "open":
            work.append((req, "file", ridx))
    if opts.fix_msgid:
        work.append((
            {
                "id": "inline",
                "msgid": opts.fix_msgid,
                "problem": opts.fix_problem or "",
                "translation": opts.fix_translation,
            },
            "inline",
            None,
        ))
    if not work:
        return

    touched = False
    for pos, (req, origin, ridx) in enumerate(work, start=1):
        req_id = str(req.get("id") or ("inline" if origin == "inline" else f"request-{pos}"))
        msgid = req.get("msgid")
        if not isinstance(msgid, str) or not msgid:
            run.fixes_unresolved.append(FixUnresolved(id=req_id, msgid="", error="missing msgid", origin=origin))
            logger(f"[{ws.lang}] fix {req_id} unresolved: missing msgid")
            if origin == "file" and ridx is not None:
                file_requests[ridx]["error"] = "missing msgid"
                touched = True
            continue

        units = ws.units
        matches = [u for u in units if u.get("layer") == "player" and u["msgid"] == msgid]
        if len(matches) != 1:
            error = ("msgid not found in the current player catalogue" if not matches
                     else f"msgid matches {len(matches)} player units")
            run.fixes_unresolved.append(FixUnresolved(id=req_id, msgid=msgid, error=error, origin=origin))
            logger(f"[{ws.lang}] fix {req_id} unresolved: {error}")
            if origin == "file" and ridx is not None:
                file_requests[ridx]["id"] = req_id
                file_requests[ridx]["error"] = error
                touched = True
            continue

        u = matches[0]
        old_value = u.get("msgstr_plural") if u.get("msgid_plural") else u.get("msgstr", "")
        idx, old = u["i"], _display(old_value)
        explicit = req.get("translation")
        text: str | list[str] | None = None
        error: str | None = None
        source = "explicit"
        if _valid_value(explicit):
            applied, errors = _apply_repair_map(ws, {idx: explicit})
            if idx in applied:
                text = explicit
            else:
                error = errors.get(idx, "repair-map rejected the translation")
        else:
            source = "model"
            problem = str(req.get("problem") or "").strip() or (
                "flagged as incorrect by a reviewer; provide a corrected translation"
            )
            previous = old_value
            last_error: str | None = None
            for _attempt in range(max(1, opts.validation_repair_rounds)):
                entry = {"i": idx, "msgid": msgid, "problem": problem}
                if previous:
                    entry["previous_translation"] = previous
                for key in ("msgid_plural", "plural_forms", "main", "comment"):
                    if u.get(key):
                        entry[key] = u[key]
                try:
                    response = _request(provider, [entry], system, sleep=sleep)
                except ProviderError as exc:
                    run.error = f"provider error during fix request: {exc}"
                    error = f"provider error: {exc}"
                    break
                _count(run, response)
                candidate = response.translations.get(idx)
                if not _valid_value(candidate):
                    last_error = "model returned no translation"
                    break
                applied, errors = _apply_repair_map(ws, {idx: candidate})
                if idx in applied:
                    text = candidate
                    break
                last_error = errors.get(idx, "repair-map rejected the translation")
                previous = candidate
                problem = last_error
            if text is None and error is None:
                error = last_error or "model returned no translation"

        if text is not None:
            run.fixes_applied.append(FixApplied(
                id=req_id, msgid=msgid, i=idx, old=old, new=_display(text), source=source, origin=origin,
            ))
            logger(f"[{ws.lang}] fix {req_id}: {source} translation applied to [{idx}] {msgid[:60]!r}")
            if origin == "file" and ridx is not None:
                req = file_requests[ridx]
                req["id"] = req_id
                req["status"] = "applied"
                req["applied_by"] = source
                req["applied_version"] = ""
                req.pop("error", None)
                touched = True
        else:
            error = error or "unknown error"
            run.fixes_unresolved.append(FixUnresolved(id=req_id, msgid=msgid, error=error, origin=origin))
            logger(f"[{ws.lang}] fix {req_id} unresolved: {error}")
            if origin == "file" and ridx is not None:
                file_requests[ridx]["id"] = req_id
                file_requests[ridx]["error"] = error
                touched = True
        if run.error and run.error.startswith("provider error during fix request"):
            break
    if touched:
        ws.save_fix_requests(file_requests)


def parse_consistency(report_path: Path) -> ConsistencyReport:
    rep = ConsistencyReport()
    if not report_path.exists():
        return rep
    counts: Counter[str] = Counter()
    for line in report_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        parts = line.split("\t", 2)
        if len(parts) < 3:
            continue
        kind, idx, detail = parts
        counts[kind] += 1
        rep.rows += 1
        if len(rep.samples) < 15:
            rep.samples.append(f"[{kind}] {idx}: {detail[:160]}")
    rep.findings = dict(counts)
    return rep


def _translate_chunk(
    ws: Workspace,
    chunk: dict,
    provider: Provider,
    system: str,
    opts: RunOptions,
    requests: ThreadPoolExecutor,
    sleep=time.sleep,
) -> ChunkOutcome:
    """Translate and import one chunk; its batches share the run-wide `requests` pool."""
    name = chunk["chunk"]
    entries = chunk["entries"]
    by_i = {e["i"]: e for e in entries}
    outcome = ChunkOutcome(name=name, entries=len(entries))
    results: dict[int, str | list[str]] = {}
    previous: dict[int, str | list[str]] = {}
    pending_repairs: dict[int, str] = {}
    failed_once: set[int] = set()
    map_path = ws.work / "maps" / f"{name}.json"

    def call(entry_list: list[dict]) -> None:
        batches = make_batches(entry_list, opts.max_batch_entries, opts.max_batch_chars)
        futures = [requests.submit(_request, provider, batch, system, sleep) for batch in batches]
        error: ProviderError | None = None
        for batch, future in zip(batches, futures):
            if error and future.cancel():
                continue
            try:
                response = future.result()
            except ProviderError as exc:
                error = error or exc
                continue
            _count(outcome, response)
            for entry in batch:
                idx = entry["i"]
                text = response.translations.get(idx)
                if _valid_value(text):
                    results[idx] = text
                else:
                    pending_repairs.setdefault(idx, "not returned by the model")
        if error:
            raise error

    def try_import():
        write_json(map_path, {str(i): results[i] for i in sorted(results)})
        return ws.cli("import-map", name, check=False)

    try:
        call(entries)
    except ProviderError as exc:
        outcome.error = f"provider error: {exc}"
        return outcome
    failed_once.update(pending_repairs)

    result = try_import()
    rounds = 0
    while result.returncode != 0:
        errors = parse_import_errors(result.stdout)
        for idx, msg in errors.items():
            if idx in by_i:
                if idx in results:
                    previous[idx] = results[idx]
                results.pop(idx, None)
                pending_repairs[idx] = msg
                failed_once.add(idx)
        if not pending_repairs:
            outcome.error = f"import-map failed: {result.output[:600]}"
            return outcome
        if rounds >= opts.max_repair_rounds:
            break
        rounds += 1
        repair_entries = []
        for idx in sorted(pending_repairs):
            if idx in by_i:
                entry = dict(by_i[idx])
                entry["problem"] = pending_repairs[idx]
                if idx in previous:
                    entry["previous_translation"] = previous[idx]
                repair_entries.append(entry)
        pending_repairs = {}
        try:
            call(repair_entries)
        except ProviderError as exc:
            outcome.error = f"provider error during repair: {exc}"
            return outcome
        failed_once.update(pending_repairs)
        result = try_import()

    if result.returncode != 0:
        # Repair rounds exhausted: keep the English source for whatever still fails so
        # the batch can be imported, and list it for a human in the report.
        guard = 0
        while result.returncode != 0 and guard < 60:
            guard += 1
            errors = parse_import_errors(result.stdout)
            targets = {idx: msg for idx, msg in errors.items() if idx in by_i}
            for idx in sorted(by_i):
                if idx not in results and idx not in targets:
                    targets[idx] = pending_repairs.get(idx, "missing from map")
            if not targets:
                break
            for idx, msg in targets.items():
                results[idx] = english_forms(by_i[idx], int(by_i[idx].get("plural_forms") or 0) or None)
                outcome.fallbacks.append(Fallback(i=idx, msgid=by_i[idx]["msgid"], error=msg))
            pending_repairs.clear()
            result = try_import()
        if result.returncode != 0:
            outcome.error = f"import-map failed after fallback: {result.output[:600]}"
            return outcome

    outcome.ok = True
    fallback_ids = {f.i for f in outcome.fallbacks}
    outcome.repaired = len(failed_once - fallback_ids)
    return outcome


def run_language(
    repo: Path,
    lang: str,
    pot_path: Path,
    pot_version: str,
    provider: Provider,
    options: RunOptions | None = None,
    logger=print,
    sleep=time.sleep,
    resume: Resume | None = None,
) -> LanguageRun:
    """Translate what is pending. `resume` carries this version's work that is not merged yet."""
    options = options or RunOptions()
    repo, pot_path = Path(repo), Path(pot_path)
    ws = load_workspace(repo, lang)
    cfg = ws.config
    previous_version = cfg.get("translation_version", "v1.0.0")
    requested_version = (
        validate_requested_version(ws, previous_version, options.translation_version)
        if options.translation_version
        else None
    )
    run = LanguageRun(
        lang=lang,
        language_name=cfg.get("language_name", lang),
        pot_version=pot_version,
        provider=getattr(provider, "name", "?"),
        model=getattr(provider, "model", ""),
        dry_run=options.dry_run,
        limit=options.limit,
        previous_version=previous_version,
        translation_version=previous_version,
    )

    install_pot(ws, pot_path)
    if resume:
        overlay = ws.work / "maps" / "resume.po"
        overlay.parent.mkdir(parents=True, exist_ok=True)
        overlay.write_text(resume.catalogue, encoding="utf-8")
        build = ws.cli("build", "--overlay", str(overlay))
        ws.adopt_applied_fixes(resume.fix_requests)
        run.resumed = int(RESUMED_RE.search(build.stdout).group(1))
        logger(f"[{lang}] resumed {run.resumed} translation(s) from unmerged work")
    else:
        build = ws.cli("build")
    m = KEPT_RE.search(build.stdout)
    run.kept = int(m.group(1)) if m else 0
    units = ws.units
    pending = pending_units(units)
    players = [u for u in units if u.get("layer") == "player"]
    run.pending_before = len(pending)
    run.player_total = len(players)
    run.non_player = len(units) - len(players)
    hotfixed = {r.get("msgid") for r in ws.load_fix_requests() if r.get("status") == "applied"}
    run.reworded = [
        Reworded(i=u["i"], msgid=u["msgid"], old_msgid=u["reworded_from"]["msgid"],
                 old_translation=u["reworded_from"]["translation"],
                 hotfixed=u["reworded_from"]["msgid"] in hotfixed)
        for u in pending if u.get("reworded_from")
    ]
    system = build_static_prompt(ws)
    content_repaired = False

    if pending:
        ws.cli("chunks", *(["--reword-hints"] if options.reword_hints else []))
        names = read_manifest_names(ws.work / "chunks" / "manifest.tsv")
        chunks = [read_json(ws.work / "chunks" / f"{n}.json") for n in names]
        run.chunks_planned = len(chunks)
        selected = select_chunks(chunks, options.limit)
        run.chunks_run = len(selected)
        planned_entries = sum(int(c.get("count", len(c.get("entries", [])))) for c in selected)
        logger(f"[{lang}] pending={run.pending_before}; translating {planned_entries} entries in "
               f"{len(selected)}/{len(chunks)} chunk(s)")

        order = [c["chunk"] for c in selected]
        outcomes: dict[str, ChunkOutcome] = {}
        # Chunk threads only wait and import; `requests` is what limits concurrent model calls.
        with ThreadPoolExecutor(max_workers=max(1, options.concurrency)) as requests, \
                ThreadPoolExecutor(max_workers=max(1, len(selected))) as pool:
            futures = {
                pool.submit(_translate_chunk, ws, c, provider, system, options, requests, sleep): c["chunk"]
                for c in selected
            }
            for fut in as_completed(futures):
                cname = futures[fut]
                try:
                    outcomes[cname] = fut.result()
                except Exception as exc:  # noqa: BLE001 - one chunk must not sink the others
                    outcomes[cname] = ChunkOutcome(name=cname, error=f"{type(exc).__name__}: {exc}")
        run.chunks = [outcomes[n] for n in order if n in outcomes]
        run.requests = sum(c.requests for c in run.chunks)
        run.tokens_in = sum(c.tokens_in for c in run.chunks)
        run.tokens_out = sum(c.tokens_out for c in run.chunks)
        run.tokens_cached = sum(c.tokens_cached for c in run.chunks)
        run.tokens_reasoning = sum(c.tokens_reasoning for c in run.chunks)
        run.repaired = sum(c.repaired for c in run.chunks)
        run.fallbacks = [fb for c in run.chunks for fb in c.fallbacks]
        for c in run.chunks:
            if c.ok:
                logger(f"[{lang}]   {c.name}: {c.entries} entries, requests={c.requests}, "
                       f"repaired={c.repaired}, fallback={len(c.fallbacks)}")
            else:
                logger(f"[{lang}]   {c.name}: FAILED {c.error}")

        batch_files = [
            str(ws.work / "translations" / f"tr_{c.name}.json")
            for c in run.chunks
            if c.ok and (ws.work / "translations" / f"tr_{c.name}.json").exists()
        ]
        if batch_files:
            try:
                ws.cli("apply", "--batch", *batch_files)
            except CliError as exc:
                run.error = f"apply failed: {exc}"
        elif not run.error:
            run.error = "no chunk produced a batch"
    else:
        logger(f"[{lang}] nothing to translate ({run.player_total} player entries already translated); checking validation")

    if cfg.get("game_japanese"):
        synced = GAME_JA_SYNCED_RE.search(ws.cli("game-ja").stdout)
        run.game_synced = int(synced.group(1))
        logger(f"[{lang}] took the game's own Japanese for {run.game_synced} entry(ies)")

    _apply_fix_requests(ws, run, provider, system, options, logger=logger, sleep=sleep)

    ws.cli("export")
    complete = options.limit is None
    run.validation = _run_validate(ws, complete)
    run.pending_after = len(pending_units(ws.units))

    chunk_failed = any(not c.ok for c in run.chunks)
    if complete and run.validation.errors and not (run.error or chunk_failed):
        content_repaired = _repair_validation_errors(ws, run, provider, system, options, logger=logger, sleep=sleep)
        run.pending_after = len(pending_units(ws.units))

    if (run.pending_before == 0 and not run.resumed and not content_repaired and not run.game_synced
            and run.validation.errors == 0 and not run.error
            and not run.fixes_applied and not run.fixes_unresolved):
        run.status = "up_to_date"
        logger(f"[{lang}] up to date ({run.player_total} player entries already translated, 0 validation errors)")
        return run

    ws.cli("consistency", check=False)
    run.consistency = parse_consistency(ws.root / "out" / "consistency_report.txt")

    if run.error or chunk_failed or run.validation.errors or run.fixes_unresolved:
        run.status = "failed"
    elif run.pending_after > 0:
        run.status = "partial"
    else:
        run.status = "updated"

    if run.pending_before > run.pending_after or run.resumed or content_repaired or run.fixes_applied or run.game_synced:
        version = requested_version or next_translation_version(ws, previous_version)
        run.translation_version = version
        cfg["translation_version"] = version
        ws.save_config(cfg)
        dist_name = ws.install_name(version)
        dist_dir = ws.root / "dist"
        dist_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ws.out_po, dist_dir / dist_name)
        run.dist_file = str((dist_dir / dist_name).relative_to(repo)).replace("\\", "/")

    if any(f.origin == "file" for f in run.fixes_applied):
        saved = ws.load_fix_requests()
        applied_ids = {f.id for f in run.fixes_applied if f.origin == "file"}
        updated_version = False
        for req in saved:
            if str(req.get("id") or "") in applied_ids and req.get("status") == "applied" and not req.get("applied_version"):
                req["applied_version"] = run.translation_version
                updated_version = True
        if updated_version:
            ws.save_fix_requests(saved)

    logger(f"[{lang}] status={run.status} translated={run.translated} pending_after={run.pending_after} "
           f"fallbacks={len(run.fallbacks)} validation_errors={run.validation.errors}")
    return run
