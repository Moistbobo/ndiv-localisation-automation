"""Release notes typed into the release PR, and the Discord announcement of a published release.

`build` runs before the GitHub release is created, so that a failure publishes nothing. `post` runs afterwards, in its
own job, so that it can be retried without creating a second release.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

import httpx

from .cli import make_provider
from .providers import ProviderError, TranslationRequest
from .publish import PublishError, _run
from .release import prepare_release

NOTES_HEADING = "## Release notes"
NOTES_HELP = "_Edit this description and type the notes in English under this heading. " \
    "Leave it empty for a release without notes. They are translated when you merge._"
TABLE_HEADER = "| Language |"
RELEASE_PAGE_URL = "https://github.com/{repository}/releases/tag/{tag}"
MESSAGE_LIMIT = 2000
SUPPRESS_EMBEDS = 4

SYSTEM_PROMPT = """You translate release notes for a fan translation of the game Never Die in Vain.
The user message is JSON with the English notes and a list of target languages, each with an id.
Translate the notes into every target language. Keep the line breaks, markdown, version numbers and file names.
Reply with JSON only: {"translations": {"<id>": "<translated notes>"}}"""


def notes_box(notes: str) -> str:
    return f"{NOTES_HEADING}\n\n{NOTES_HELP}\n\n{notes}\n"


def read_notes(body: str) -> str | None:
    """Everything typed between the notes heading and the language table, or None if the heading is gone."""
    body = (body or "").replace("\r\n", "\n")
    _, heading, rest = body.partition(NOTES_HEADING)
    if not heading:
        return None
    notes = re.sub(r"<!--.*?-->", "", rest.partition(f"\n{TABLE_HEADER}")[0], flags=re.DOTALL)
    return "\n".join(line for line in notes.split("\n") if not line.startswith(NOTES_HELP[:24])).strip()


def translate_notes(provider, notes: str, languages: dict[str, str], *, attempts: int = 3) -> dict[str, str]:
    """lang -> translated notes, for every language or not at all."""
    codes = list(languages)
    targets = [{"id": i, "language": languages[code], "code": code} for i, code in enumerate(codes)]
    request = TranslationRequest(
        system=SYSTEM_PROMPT,
        user=json.dumps({"notes": notes, "targets": targets}, ensure_ascii=False, indent=1),
        entries=[{"i": i, "msgid": notes} for i in range(len(codes))],
    )
    problem = ""
    for _ in range(attempts):
        try:
            got = provider.translate(request).translations
        except ProviderError as exc:
            if not exc.retryable:
                raise
            problem = str(exc)
            continue
        out = {code: got[i].strip() for i, code in enumerate(codes) if isinstance(got.get(i), str) and got[i].strip()}
        if len(out) == len(codes):
            return out
        problem = "no translation for " + ", ".join(code for code in codes if code not in out)
    raise ProviderError(f"could not translate the release notes: {problem}", retryable=False)


def merged_release_notes(repo: Path, repository: str, commit: str, runner=_run) -> str:
    """Notes of the PR whose merge produced `commit`. A commit without a release PR has none."""
    listed = runner(["gh", "api", f"repos/{repository}/commits/{commit}/pulls"], repo)
    for pr in json.loads(listed.stdout or "[]"):
        if pr.get("merged_at") and pr["base"]["ref"] == "release" and pr["head"]["ref"] == "prepare-release":
            notes = read_notes(pr.get("body"))
            if notes is None:
                raise PublishError(
                    f"the description of {pr['html_url']} has lost its notes heading. Add a \"{NOTES_HEADING}\" line "
                    f"above the notes (nothing under it means no notes), then re-run this job")
            return notes
    return ""


def previous_versions(repo: Path, runner=_run) -> dict[str, str]:
    """lang -> translation version of the latest GitHub release, read from its `<lang>_<version>.zip` assets."""
    listed = json.loads(runner(["gh", "release", "list", "--limit", "1", "--json", "tagName"], repo).stdout or "[]")
    if not listed:
        return {}
    viewed = runner(["gh", "release", "view", listed[0]["tagName"], "--json", "assets"], repo)
    names = [asset["name"] for asset in json.loads(viewed.stdout)["assets"]]
    matches = (re.fullmatch(r"(.+)_(\d+)\.zip", name) for name in names)
    return {m[1]: m[2] for m in matches if m}


def change_lines(languages: list[dict], previous: dict[str, str]) -> list[str]:
    lines = []
    for item in languages:
        old, new = previous.get(item["lang"]), item["translation_version"]
        label = f"• {item['po_language']} ({item['language_name']})"
        if old is None:
            lines.append(f"{label}: new, v{new}")
        elif old != new:
            lines.append(f"{label}: v{old} → v{new}")
    included = {item["lang"] for item in languages}
    lines += [f"• {lang}: no longer included" for lang in sorted(set(previous) - included)]
    return lines or ["• No translation version changes"]


def _split(block: str, limit: int) -> list[str]:
    parts = []
    while len(block) > limit:
        cut = block.rfind("\n", 0, limit + 1)
        if cut <= 0:
            cut = block.rfind(" ", 0, limit + 1)
        if cut <= 0:
            cut = limit
        parts.append(block[:cut].rstrip())
        block = block[cut:].lstrip()
    return parts + [block]


def build_messages(manifest: dict, previous: dict[str, str], url: str, *, limit: int = MESSAGE_LIMIT) -> list[str]:
    """The announcement as Discord messages of at most `limit` characters, split between languages where possible."""
    header = [f"# NDIV {manifest['game_version']} translations", "**Changes**",
              *change_lines(manifest["languages"], previous)]
    blocks = [("", "\n".join(header))]
    notes = manifest.get("release_notes")
    if notes:
        blocks.append(("\n\n", f"**Release notes**\n{notes}"))
        for n, item in enumerate(manifest["languages"]):
            gap = "\n\n" if n == 0 else "\n"
            blocks.append((gap, f"**{item['po_language']}**\n{manifest['translations'][item['lang']]}"))
    blocks.append(("\n\n", f"**Download:** {url}"))

    messages: list[str] = []
    for gap, block in blocks:
        for part in _split(block, limit):
            if messages and len(messages[-1]) + len(gap) + len(part) <= limit:
                messages[-1] += gap + part
            else:
                messages.append(part)
    return messages


def post_messages(webhook_url: str, messages: list[str], *, transport=None, sleep=time.sleep,
                  attempts: int = 4) -> None:
    """Send the messages in order. Errors never quote the webhook URL, which is a secret."""
    url = httpx.URL(webhook_url.strip()).copy_merge_params({"wait": "true"})
    with httpx.Client(timeout=30, transport=transport) as client:
        for number, content in enumerate(messages, 1):
            payload = {"content": content, "allowed_mentions": {"parse": []}, "flags": SUPPRESS_EMBEDS}
            for attempt in range(attempts):
                try:
                    response = client.post(url, json=payload)
                except httpx.HTTPError as exc:
                    raise PublishError(f"Discord message {number} of {len(messages)}: {type(exc).__name__}") from None
                if response.status_code != 429 or attempt == attempts - 1:
                    break
                sleep(float(response.headers.get("retry-after") or 1))
            if response.status_code >= 300:
                raise PublishError(f"Discord message {number} of {len(messages)}: HTTP {response.status_code} "
                                   f"{response.text[:300]}")


def build(repo: Path, *, tag: str, out_dir: Path, repository: str, commit: str, provider=None, runner=_run) -> dict:
    """prepare_release with the PR's notes, plus out_dir/discord.json."""
    notes = merged_release_notes(repo, repository, commit, runner)
    previous = previous_versions(repo, runner)

    def translator(text: str, languages: dict[str, str]) -> dict[str, str]:
        return translate_notes(provider or make_provider("", "notes"), text, languages)

    manifest = prepare_release(repo, tag=tag, out_dir=out_dir, notes=notes, translator=translator)
    messages = build_messages(manifest, previous, RELEASE_PAGE_URL.format(repository=repository, tag=tag))
    (Path(out_dir) / "discord.json").write_text(json.dumps(messages, ensure_ascii=False, indent=2) + "\n",
                                                encoding="utf-8")
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m runner.announce", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("build", help="write the release files and the Discord messages")
    p.add_argument("--repo", default=".")
    p.add_argument("--tag", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--repository", required=True, help="owner/name on GitHub")
    p.add_argument("--commit", required=True, help="commit on the release branch")
    p = sub.add_parser("post", help="send discord.json to $DISCORD_WEBHOOK_URL")
    p.add_argument("messages", help="path of discord.json")
    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            build(Path(args.repo), tag=args.tag, out_dir=Path(args.out_dir), repository=args.repository,
                  commit=args.commit)
            print((Path(args.out_dir) / "discord.json").read_text(encoding="utf-8"))
        else:
            webhook = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
            if not webhook:
                raise PublishError("DISCORD_WEBHOOK_URL is not set")
            messages = json.loads(Path(args.messages).read_text(encoding="utf-8"))
            post_messages(webhook, messages)
            print(f"Posted {len(messages)} Discord message(s).")
    except (PublishError, ProviderError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
