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
from .models import ChunkOutcome, ConsistencyReport, Fallback, LanguageRun, ValidationReport
from .pot import bump_version
from .prompt import build_static_prompt, build_user_prompt
from .providers.base import Provider, ProviderError, TranslationRequest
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
KEPT_RE = re.compile(r"kept (\d+) translations")
VALIDATION_FIRST_RE = re.compile(r"player-facing: (\d+) / (\d+) translated; left English by design: (\d+)")
VALIDATION_SECOND_RE = re.compile(r"errors: (\d+)\s+warnings: (\d+)")


@dataclass
class RunOptions:
    limit: int | None = None
    max_repair_rounds: int = 3
    max_batch_entries: int = DEFAULT_MAX_BATCH_ENTRIES
    max_batch_chars: int = DEFAULT_MAX_BATCH_CHARS
    concurrency: int = 3
    dry_run: bool = False
    translation_version: str | None = None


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
    sleep=time.sleep,
) -> ChunkOutcome:
    name = chunk["chunk"]
    entries = chunk["entries"]
    by_i = {e["i"]: e for e in entries}
    outcome = ChunkOutcome(name=name, entries=len(entries))
    results: dict[int, str] = {}
    pending_repairs: dict[int, str] = {}
    failed_once: set[int] = set()
    map_path = ws.work / "maps" / f"{name}.json"

    def call(entry_list: list[dict]) -> None:
        for batch in make_batches(entry_list, opts.max_batch_entries, opts.max_batch_chars):
            response = _request(provider, batch, system, sleep=sleep)
            outcome.requests += 1
            outcome.tokens_in += response.input_tokens or 0
            outcome.tokens_out += response.output_tokens or 0
            for entry in batch:
                idx = entry["i"]
                text = response.translations.get(idx)
                if isinstance(text, str) and text != "":
                    results[idx] = text
                else:
                    pending_repairs.setdefault(idx, "not returned by the model")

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
                results.pop(idx, None)
                pending_repairs[idx] = msg
                failed_once.add(idx)
        if not pending_repairs:
            outcome.error = f"import-map failed: {result.output[:600]}"
            return outcome
        if rounds >= opts.max_repair_rounds:
            break
        rounds += 1
        repair_entries = [by_i[idx] for idx in sorted(pending_repairs) if idx in by_i]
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
                results[idx] = by_i[idx]["msgid"]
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
) -> LanguageRun:
    options = options or RunOptions()
    repo, pot_path = Path(repo), Path(pot_path)
    ws = load_workspace(repo, lang)
    cfg = ws.config
    previous_version = cfg.get("translation_version", "v1.0.0")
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

    archived = install_pot(ws, pot_path)
    if archived:
        logger(f"[{lang}] archived outgoing POT -> {archived}")

    build = ws.cli("build")
    m = KEPT_RE.search(build.stdout)
    run.kept = int(m.group(1)) if m else 0
    units = ws.units
    pending = pending_units(units)
    players = [u for u in units if u.get("layer") == "player"]
    run.pending_before = len(pending)
    run.player_total = len(players)
    run.non_player = len(units) - len(players)
    if not pending:
        run.pending_after = 0
        run.status = "up_to_date"
        logger(f"[{lang}] nothing to translate ({run.player_total} player entries already translated)")
        return run

    ws.cli("chunks")
    names = read_manifest_names(ws.work / "chunks" / "manifest.tsv")
    chunks = [read_json(ws.work / "chunks" / f"{n}.json") for n in names]
    run.chunks_planned = len(chunks)
    selected = select_chunks(chunks, options.limit)
    run.chunks_run = len(selected)
    planned_entries = sum(int(c.get("count", len(c.get("entries", [])))) for c in selected)
    logger(f"[{lang}] pending={run.pending_before}; translating {planned_entries} entries in "
           f"{len(selected)}/{len(chunks)} chunk(s)")

    system = build_static_prompt(ws)
    order = [c["chunk"] for c in selected]
    outcomes: dict[str, ChunkOutcome] = {}
    with ThreadPoolExecutor(max_workers=max(1, options.concurrency)) as pool:
        futures = {
            pool.submit(_translate_chunk, ws, c, provider, system, options, sleep): c["chunk"]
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

    ws.cli("export")
    complete = options.limit is None
    ws.cli("validate", *(["--complete"] if complete else []), check=False)
    run.validation = parse_validation(ws.root / "out" / "validate_report.txt")
    ws.cli("consistency", check=False)
    run.consistency = parse_consistency(ws.root / "out" / "consistency_report.txt")

    run.pending_after = len(pending_units(ws.units))

    if run.error or any(not c.ok for c in run.chunks) or run.validation.errors:
        run.status = "failed"
    elif run.pending_after > 0:
        run.status = "partial"
    else:
        run.status = "updated"

    if run.pending_before > run.pending_after:
        version = options.translation_version or bump_version(previous_version)
        run.translation_version = version
        cfg["translation_version"] = version
        ws.save_config(cfg)
        dist_name = ws.install_name(version)
        dist_dir = ws.root / "dist"
        dist_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ws.out_po, dist_dir / dist_name)
        run.dist_file = str((dist_dir / dist_name).relative_to(repo)).replace("\\", "/")

    logger(f"[{lang}] status={run.status} translated={run.translated} pending_after={run.pending_after} "
           f"fallbacks={len(run.fallbacks)} validation_errors={run.validation.errors}")
    return run
