"""Markdown / JSON reports for a language run."""
from __future__ import annotations

import json
from pathlib import Path

from .models import LanguageRun

_STATUS_LABEL = {
    "updated": "complete",
    "partial": "partial — work remains",
    "failed": "failed — see report",
    "up_to_date": "nothing to translate",
}


def render_report(run: LanguageRun) -> str:
    title = f"## Localisation: {run.language_name} (`{run.lang}`) — {_STATUS_LABEL.get(run.status, run.status)}"
    lines = [title, ""]
    if run.error:
        lines += [f"**Error:** {run.error}", ""]

    rows = [
        ("Game POT version", run.pot_version or "—"),
        ("Translation version", run.translation_version or "—"),
        ("Previous translation version", run.previous_version or "—"),
        ("Player-facing entries", f"{run.player_total}"),
        ("Pending before this run", f"{run.pending_before}"),
        ("Translated in this run", f"{run.translated}"),
        ("Fell back to English (needs review)", f"{len(run.fallbacks)}"),
        ("Still untranslated", f"{run.pending_after}"),
        ("Kept from previous translations", f"{run.kept}"),
        ("Non-player entries left English by design", f"{run.non_player}"),
        ("Chunks translated / planned", f"{run.chunks_run} / {run.chunks_planned}"),
        ("Model requests", f"{run.requests}"),
        ("Repaired after validator feedback", f"{run.repaired}"),
        ("Repaired by validation pass", f"{run.validation_repaired}"),
        ("Auto-waived placeholders", f"{len(run.auto_waived)}"),
        ("Fix requests applied", f"{len(run.fixes_applied)}"),
        ("Fix requests unresolved", f"{len(run.fixes_unresolved)}"),
        ("Tokens in / out", f"{run.tokens_in} / {run.tokens_out}"),
        ("Model", f"`{run.model or '—'}` via `{run.provider or '—'}`"),
        ("Output catalogue", f"`{run.dist_file}`" if run.dist_file else "—"),
    ]
    if run.dry_run:
        rows.append(("Mode", "dry run — nothing published"))
    if run.validation is not None:
        v = run.validation
        rows.append(("Validation", f"{v.errors} error(s), {v.warnings} warning(s)"))
    if run.consistency is not None:
        c = run.consistency
        summary = ", ".join(f"{k}: {n}" for k, n in sorted(c.findings.items())) or "none"
        rows.append(("Consistency findings", f"{c.rows} total ({summary})"))
    if run.branch:
        rows.append(("Branch", f"`{run.branch}`"))
    if run.pr_url:
        rows.append(("Pull request", run.pr_url))

    lines += ["| | |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in rows]
    lines.append("")

    failed = run.failed_chunks
    if failed:
        lines.append("### Failed chunks")
        lines.append("")
        for c in failed:
            lines.append(f"- `{c.name}`: {c.error or 'unknown error'}")
        lines.append("")

    if run.auto_waived:
        lines.append("### Auto-waived placeholders")
        lines.append("")
        lines.append("These translations naturally drop only English grammar placeholders (plural `%s`, pronoun slots "
                     "such as `{her}`/`{them}`) and keep every data placeholder. Their indices were added to "
                     "`placeholder_exceptions` in `work/config.json` so the validator accepts them from now on.")
        lines.append("")
        for w in run.auto_waived[:50]:
            src = w.msgid.replace("\n", "\\n")
            if len(src) > 110:
                src = src[:107] + "..."
            dropped = ", ".join(f"`{d}`" for d in w.dropped)
            lines.append(f"- `[{w.i}]` dropped {dropped} :: `{src}`")
        if len(run.auto_waived) > 50:
            lines.append(f"- ... and {len(run.auto_waived) - 50} more")
        lines.append("")

    if run.fixes_applied or run.fixes_unresolved:
        lines.append("### Fix requests")
        lines.append("")
        if run.fixes_applied:
            lines.append("Applied:")
            lines.append("")
            for fx in run.fixes_applied:
                old = fx.old.replace("\n", "\\n")
                new = fx.new.replace("\n", "\\n")
                src = fx.msgid.replace("\n", "\\n")
                if len(old) > 90:
                    old = old[:87] + "..."
                if len(new) > 90:
                    new = new[:87] + "..."
                if len(src) > 110:
                    src = src[:107] + "..."
                lines.append(
                    f"- `{fx.id}` ({fx.origin}, {fx.source}): `{old}` -> `{new}` for [{fx.i}] `{src}`"
                )
            lines.append("")
            lines.append("")
        if run.fixes_unresolved:
            lines.append("Unresolved (the previous translation was kept):")
            lines.append("")
            for fx in run.fixes_unresolved:
                src = fx.msgid.replace("\n", "\\n")
                if len(src) > 110:
                    src = src[:107] + "..."
                lines.append(f"- `{fx.id}` ({fx.origin}): {fx.error} :: `{src}`")
            lines.append("")
            lines.append("")

    if run.fallbacks:
        lines.append("### Entries that fell back to English (needs a human)")
        lines.append("")
        lines.append("These failed validation after the repair rounds, so the English source was kept to let the "
                     "batch import. Review or rewrite them, then re-run.")
        lines.append("")
        for fb in run.fallbacks[:50]:
            src = fb.msgid.replace("\n", "\\n")
            if len(src) > 110:
                src = src[:107] + "..."
            lines.append(f"- `[{fb.i}]` {fb.error} :: `{src}`")
        if len(run.fallbacks) > 50:
            lines.append(f"- ... and {len(run.fallbacks) - 50} more")
        lines.append("")

    if run.validation is not None and run.validation.error_lines:
        lines.append("### Validation errors")
        lines.append("")
        for e in run.validation.error_lines[:30]:
            lines.append(f"- {e}")
        if len(run.validation.error_lines) > 30:
            lines.append(f"- ... and {len(run.validation.error_lines) - 30} more (see `out/validate_report.txt`)")
        lines.append("")

    if run.consistency is not None and run.consistency.findings:
        lines.append("### Consistency findings (informational)")
        lines.append("")
        for kind, n in sorted(run.consistency.findings.items()):
            lines.append(f"- {kind}: {n}")
        if run.consistency.samples:
            lines.append("")
            lines.append("First findings:")
            lines.append("")
            for row in run.consistency.samples[:15]:
                lines.append(f"- {row}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def write_reports(run: LanguageRun, report_dir: Path, body: str | None = None) -> tuple[Path, Path]:
    report_dir = Path(report_dir)
    report_dir.mkdir(parents=True, exist_ok=True)
    md_path = report_dir / f"{run.lang}.md"
    json_path = report_dir / f"{run.lang}.json"
    md_path.write_text(body if body is not None else render_report(run), encoding="utf-8")
    json_path.write_text(json.dumps(run.to_dict(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return md_path, json_path
