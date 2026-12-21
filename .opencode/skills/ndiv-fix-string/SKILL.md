---
name: NDIV fix a localised string
description: Use when the user says a translated string in a language workspace "looks wrong" or should say something specific — e.g. "in Japanese, the sortie button text is wrong", "change this Latin string to X". Turns the report into a per-language fix request (work/fix_requests.json push or inline Localise workflow_dispatch) so the workflow applies, validates and ships it through a language PR. Not for new POT files or new languages.
---

# Submit a localisation fix request

Fix requests are stored per existing language at
`translations/ndiv_translation_<lang>/work/fix_requests.json`. The **Localise** workflow
runs when that file changes on `main` and applies open requests to existing entries as
well as pending ones, validates them, bumps the integer `translation_version` and opens or
updates the language PR `loc/<lang>/<game-version>`. A clean fix produces a ready PR; an
unresolved fix leaves the old translation untouched and produces a failed/draft PR with the
reason in the report.

## 1. Identify the string

- Determine the language code from the user (`ja`, `zh_TW`, `la`, ...) and confirm the
  workspace exists: `translations/ndiv_translation_<lang>/work/config.json`.
- Find the English source `msgid` and current translation in
  `translations/ndiv_translation_<lang>/work/units.json` (match player-layer entries,
  case-insensitively or by a distinctive substring). If several entries could match, ask
  the user which one, quoting the candidates and their current translations.
- The `msgid` is the stable key — never use a POT index in a request.

## 2. Choose the capture method

### File queue (durable, triggers on push)

Edit `translations/ndiv_translation_<lang>/work/fix_requests.json` (create it with
`{"requests": []}` if absent), preserving all existing requests:

```json
{
  "requests": [
    {
      "id": "short-unique-id",
      "msgid": "Exact English source string",
      "problem": "What is wrong / how it should read",
      "translation": null,
      "status": "open"
    }
  ]
}
```

- If the user gave exact replacement wording, put it in `"translation"` and keep
  `"problem"` as a short description (or empty).
- If the user only said it looks wrong, set `"translation": null` and describe the
  complaint in `"problem"`; the workflow asks the model for a corrected translation with
  the current translation and the problem.
- Use a unique `id` (e.g. date + short slug, or the next integer for that language).
- Commit only the workspace change on `main` in repository style (`git commit -m ...`) and push.
  Never disable signing (`-c commit.gpgSign=false`, `--no-gpg-sign`) or override the author identity;
  commits must stay signed with the machine's configured SSH key.
  Do not edit `work/units.json`, translations or maps by hand.

### Inline manual dispatch (no repo edit)

If the user prefers not to commit a request, trigger the workflow directly:

```powershell
gh workflow run localise.yml -f languages=ja -f fix_msgid="Exact English source string" `
  -f fix_problem="What is wrong / how it should read" -f fix_translation="Exact replacement (optional)"
```

`languages` must be exactly one language code when `fix_msgid` is set; omit `fix_translation`
to let the model rewrite it. The inline request is recorded in the run report/PR body and is
not saved to `fix_requests.json`.

## 3. Verify

- Push path: check that the **Localise** run triggered on `fix_requests.json` and inspect
  the language run report / PR. The request should be marked `"status": "applied"` with
  `applied_version` and `applied_by` (`explicit` or `model`); an unresolved request stays
  `open` with an `error` and the report explains why.
- Dispatch path: watch the run (`gh run list`, `gh run watch`) and report the PR URL.
- Never touch other languages' workspaces or the shared runner for a single-string fix.
