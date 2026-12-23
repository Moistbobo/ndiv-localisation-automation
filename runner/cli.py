"""Command-line entry point: `loc-auto plan`, `run`, `collect` and `triage`."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from .collect import collect, load_runs
from .plan import github_matrix, plan_all, render_plan
from .pot import derive_pot_version
from .providers import FakeProvider, OpenAICompatProvider
from .publish import language_branch, publish_run, unmerged_work
from .report import render_report, write_reports
from .translate import RunOptions, run_language
from .triage import find_suspects, previous_pot, render_triage


def _log(message: str) -> None:
    print(message, file=sys.stderr, flush=True)


def _append_github_output(path: str, values: dict) -> None:
    with open(path, "a", encoding="utf-8") as fh:
        for key, value in values.items():
            text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, separators=(",", ":"))
            fh.write(f"{key}={text}\n")


def _split_languages(raw: str | None) -> list[str] | None:
    if not raw:
        return None
    langs = [part.strip() for part in raw.replace(",", " ").split() if part.strip()]
    return langs or None


def make_provider(name: str, lang: str, model: str | None = None, base_url: str | None = None):
    name = (name or os.environ.get("LOC_PROVIDER") or "openai_compat").strip()
    if name == "fake":
        return FakeProvider()
    if name != "openai_compat":
        raise ValueError(f"unknown provider {name!r} (supported: openai_compat, fake)")
    suffix = lang.upper().replace("-", "_")
    chosen_model = model or os.environ.get(f"LLM_MODEL_{suffix}") or os.environ.get("LLM_MODEL")
    chosen_base = (
        base_url or os.environ.get(f"LLM_BASE_URL_{suffix}") or os.environ.get("LLM_BASE_URL")
        or "https://api.openai.com/v1"
    )
    api_key = os.environ.get(f"LLM_API_KEY_{suffix}") or os.environ.get("LLM_API_KEY") or ""
    if not chosen_model:
        raise ValueError("no model configured: set LLM_MODEL (or LLM_MODEL_<LANG>) or pass --model")
    if not api_key:
        raise ValueError("no API key configured: set LLM_API_KEY")
    temperature = os.environ.get("LLM_TEMPERATURE")
    return OpenAICompatProvider(
        base_url=chosen_base,
        api_key=api_key,
        model=chosen_model,
        temperature=float(temperature) if temperature else None,
    )


def cmd_plan(args) -> int:
    repo = Path(args.repo).resolve()
    pot = Path(args.pot)
    if not pot.is_absolute():
        pot = repo / pot
    plans = plan_all(
        repo, pot, _split_languages(args.languages),
        allow_new=args.start_new, inline_fix_lang=args.fix_lang or None,
    )
    for p in plans:
        flags = []
        if p.is_new:
            flags.append("new" + (", manual start" if p.allow_new else ", manual start required"))
        if not p.enabled:
            flags.append("disabled")
        suffix = f" [{'; '.join(flags)}]" if flags else ""
        _log(f"plan: {p.lang} ({p.language_name}): pending={p.pending} "
             f"translated={p.translated}/{p.player_total} version={p.translation_version}"
             f"{f' fix_requests={p.fix_requests}' if p.fix_requests else ''}{suffix}")
    matrix = github_matrix(plans)
    payload = {"pot": str(pot), "plans": [p.to_dict() for p in plans], "matrix": matrix}
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if args.summary:
        summary = Path(args.summary)
        summary.parent.mkdir(parents=True, exist_ok=True)
        text = render_plan(plans, pot, args.pot_version or "")
        older = previous_pot(repo, pot)
        if older:
            text += "\n" + render_triage(find_suspects(pot, older), pot, older)
        summary.write_text(text, encoding="utf-8")
    if args.github_output:
        _append_github_output(args.github_output, {
            "matrix": matrix,
            "any_pending": "true" if matrix["include"] else "false",
        })
    if not args.out and not args.github_output:
        print(json.dumps(payload, ensure_ascii=False))
    return 0


def cmd_triage(args) -> int:
    new, old = Path(args.pot), Path(args.against)
    sys.stdout.reconfigure(encoding="utf-8")
    print(render_triage(find_suspects(new, old), new, old, limit=None))
    return 0


def cmd_run(args) -> int:
    repo = Path(args.repo).resolve()
    pot = Path(args.pot)
    if not pot.is_absolute():
        pot = repo / pot
    if not pot.is_file():
        raise FileNotFoundError(f"POT not found: {pot}")
    if (args.fix_problem or args.fix_translation) and not args.fix_msgid:
        raise ValueError("--fix-problem and --fix-translation require --fix-msgid")
    pot_version = args.pot_version or derive_pot_version(pot)
    provider = make_provider(args.provider, args.lang, args.model, args.base_url)
    concurrency = args.concurrency or int(os.environ.get("LLM_CONCURRENCY", "3") or 3)
    options = RunOptions(
        limit=args.limit,
        dry_run=args.dry_run,
        translation_version=args.translation_version,
        concurrency=concurrency,
        max_repair_rounds=args.max_repair_rounds,
        fix_msgid=args.fix_msgid,
        fix_problem=args.fix_problem or "",
        fix_translation=args.fix_translation,
        reword_hints=args.reword_hints,
    )
    offline = args.no_publish or args.dry_run
    resume = None if offline else unmerged_work(repo, args.lang, pot_version)
    run = run_language(repo, args.lang, pot, pot_version, provider, options, logger=_log, resume=resume)
    if run.status != "up_to_date":
        run.branch = language_branch(run.lang, pot_version)
    body = render_report(run)

    should_publish = not offline and run.status != "up_to_date"
    if should_publish:
        try:
            result = publish_run(repo, run, body, base=args.base_branch)
            run.pr_url, run.draft, run.commit = result.url, result.draft, result.commit
        except Exception as exc:  # noqa: BLE001 - report the failure instead of losing the run record
            _log(f"[{args.lang}] publish failed: {exc}")
            run.error = f"{run.error + '; ' if run.error else ''}publish failed: {exc}"
            run.status = "failed"
        body = render_report(run)

    report_dir = Path(args.report_dir).resolve() if args.report_dir else (repo / ".loc-auto" / "reports")
    md_path, json_path = write_reports(run, report_dir, body)
    _log(f"[{args.lang}] report: {md_path}")
    if args.github_output:
        _append_github_output(args.github_output, {
            "status": run.status,
            "pr_url": run.pr_url or "",
            "branch": run.branch or "",
            "translation_version": run.translation_version or "",
            "dist_file": run.dist_file or "",
            "report_md": str(md_path),
        })
    return 0 if run.status in ("updated", "partial", "up_to_date") else 1


def cmd_collect(args) -> int:
    result = collect(Path(args.repo).resolve(), args.pot_version, load_runs(Path(args.reports), args.pot_version),
                     base=args.base_branch, logger=_log)
    print(f"## Combined pull request\n\n{result.url} ({', '.join(result.languages)})" if result
          else "## Combined pull request\n\nNo clean language to collect.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="loc-auto", description="NDIV localisation automation runner")
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("plan", help="discover languages and count pending entries for a POT")
    p.add_argument("--repo", required=True, help="localisation repo checkout (holds translations/ndiv_translation_*)")
    p.add_argument("--pot", required=True, help="new POT file (absolute or relative to --repo)")
    p.add_argument("--languages", help="comma/space separated language filter")
    p.add_argument("--start-new", action="store_true",
                   help="manually start brand-new languages named in --languages (ignored without an explicit selection)")
    p.add_argument("--fix-lang", help="language with a manual inline fix request; counts as fix work")
    p.add_argument("--out", help="write the plan JSON here")
    p.add_argument("--summary", help="write a markdown plan table here (for the job summary)")
    p.add_argument("--pot-version", help="game version label shown in the summary (optional)")
    p.add_argument("--github-output", help="append matrix/any_pending to this $GITHUB_OUTPUT file")
    p.set_defaults(func=cmd_plan)

    p = sub.add_parser("run", help="translate one language and push its branch")
    p.add_argument("--repo", required=True, help="localisation repo checkout")
    p.add_argument("--pot", required=True, help="new POT file (absolute or relative to --repo)")
    p.add_argument("--lang", required=True, help="language code, e.g. ja")
    p.add_argument("--pot-version", help="game version label (default: derived from the POT file name)")
    p.add_argument("--translation-version", help="override the output version label (default: next integer)")
    p.add_argument("--limit", type=int, help="translate only the first whole chunks up to this many entries")
    p.add_argument("--dry-run", action="store_true", help="translate locally but never push or open a PR")
    p.add_argument("--no-publish", action="store_true", help="alias for --dry-run for publishing only")
    p.add_argument("--provider", help="openai_compat (default) or fake")
    p.add_argument("--model", help="default: $LLM_MODEL_<LANG> or $LLM_MODEL")
    p.add_argument("--base-url", help="LLM base URL (openai_compat); default: $LLM_BASE_URL[_<LANG>]")
    p.add_argument("--concurrency", type=int, help="chunks translated in parallel (default: $LLM_CONCURRENCY or 3)")
    p.add_argument("--max-repair-rounds", type=int, default=3)
    p.add_argument("--fix-msgid", help="inline fix request: exact English msgid of the string to fix")
    p.add_argument("--fix-problem", help="inline fix request: what is wrong with the current translation")
    p.add_argument("--fix-translation", help="inline fix request: exact replacement translation (skips the model)")
    p.add_argument("--reword-hints", action="store_true",
                   help="show the model the old source and translation of reworded strings (changes wording; off by default)")
    p.add_argument("--base-branch", default="main")
    p.add_argument("--report-dir", help="where to write <lang>.md and <lang>.json (default: .loc-auto/reports)")
    p.add_argument("--github-output", help="append status/pr_url/... to this $GITHUB_OUTPUT file")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("collect", help="put the clean language branches of a workflow run into one PR")
    p.add_argument("--repo", required=True, help="localisation repo checkout at the commit the languages were run from")
    p.add_argument("--pot-version", required=True, help="game version label")
    p.add_argument("--reports", required=True, help="folder with the downloaded language artifacts")
    p.add_argument("--base-branch", default="main")
    p.set_defaults(func=cmd_collect)

    p = sub.add_parser("triage", help="list added strings that look like non-player text (advice only)")
    p.add_argument("--pot", required=True, help="new POT file")
    p.add_argument("--against", required=True, help="previous POT file")
    p.set_defaults(func=cmd_triage)
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return int(args.func(args) or 0)
    except (ValueError, FileNotFoundError, RuntimeError) as exc:
        _log(f"error: {exc}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
