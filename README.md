# NDIV localisation automation

Push a new `ndiv.pot` to `pot/` → GitHub Actions translates it with AI, one pipeline per language → the updated workspace and the rendered `.po` come back as one pull request in this same repository.

Everything lives here: the runner, the language workspaces (`translations/ndiv_translation_<lang>/`), the POT drop folder (`pot/`).

## Usage

1. Drop the new template as `pot/ndiv-<game-version>.pot` (e.g. `pot/ndiv-0.7.8.pot`) on `main`.
2. The **Localise** workflow runs:
   - **plan** — runs `build` in a scratch copy of every workspace, counts pending player entries per language; a language with 0 pending is validated in the scratch copy so old validator errors still schedule a repair run. A language with pending entries or validation errors is scheduled when it already has existing translations and is enabled. A **completely new language** (no translated player entries yet) is never scheduled automatically on a POT push — it requires a manual start (see [New languages require a manual start](#new-languages-require-a-manual-start)).
   - **translate** — one job per scheduled language (matrix, `fail-fast: false`, concurrency group `loc-<lang>`, currently `ja`, `zh_TW`, `ru`, `es`, `de`, `fr`, `ko`, and `vi`; `la`, `uk`, `fr_CA`, `pt_BR`, and `pl` are disabled):
     1. install the new POT; if this version already has translations that are not merged yet, continue from them
     2. `build` → `chunks` (only new/changed msgids are pending; unchanged ones keep their translations)
     3. per chunk: LLM batches (sharing one pool of `LLM_CONCURRENCY` requests) → `work/maps/<chunk>.json` → `import-map`; validator errors go back to the model (≤3 rounds, with the rejected translation and error message)
     4. `apply --batch <this run's batches>` → `export` → `validate --complete`
     5. **validation repair pass** over the whole catalogue (`runner/translate.py`):
        - a kept translation that drops only a pronoun or plural brace slot (`{them}`, `{their}`, `{theyre}`, `{THEY}`, `{HAS}`, `{s}`) is accepted by the validator and listed as a warning. A missing `%s` is always an error, because the game shows the English line without it. A language with `slot_words` in its `work/config.json` (currently `ja`) translates what goes into those slots: they are written into the `.po` and the slots are required
        - every flagged entry (kept or newly translated) is sent back to the model with its rejected translation and the validator message, through `repair-map`, for up to 2 rounds
        - entries still failing fall back to the English source and are listed as "fell back to English (needs review)"
     6. `consistency`
     7. bump `translation_version` → `translations/ndiv_translation_<lang>/dist/<po_language>_<version>.po`
     8. commit the workspace on branch `loc/<lang>/<game-version>`; a partial or failed language also gets its own draft PR
   - **collect** — after all languages finish, puts every clean one into a single PR on branch `loc/combined/<game-version>`, one commit per language, then deletes their branches and closes their draft PRs. Runs even if some languages failed.
3. Review and merge the combined PR. Artifacts on the run hold the report, `.po` and validation output.

Run statuses:

| status | meaning | PR |
|---|---|---|
| `updated` | every player entry translated, `validate --complete` has 0 errors after the validation repair pass | in the combined PR |
| `partial` | `--limit` smoke run or untranslated entries remain | own draft PR |
| `failed` | a chunk/apply call failed, the provider failed during validation repair, or validation still reports errors that could not be auto-repaired (non-entry/structural errors, or a fallback that itself was rejected) | own draft PR with report |
| `up_to_date` | nothing pending and 0 validation errors for this POT | no branch, no PR |

If an entry still fails validation after the repair rounds, the runner keeps the **English source unchanged** for
that entry so the run can finish and lists it under "fell back to English (needs review)" in the PR. A provider
outage instead fails the chunk (or the validation pass) and yields a draft PR with the error; nothing is silently
replaced with English on an outage. `--limit` smoke runs skip the whole-catalogue validation repair pass.

### Providers

| `provider` | What it calls | Credentials |
|---|---|---|
| `openai_compat` (default) | `POST {LLM_BASE_URL}/chat/completions` with JSON mode (OpenAI, OpenRouter, OpenCode gateway at `https://opencode.ai/inference/openai/v1`, vLLM, ...) | `LLM_API_KEY` (+ `LLM_BASE_URL`) |
| `fake` | offline deterministic translator for tests | none |

### Repository settings

Settings → Secrets and variables → Actions (in **this** repository):

| Kind | Name | Value |
|---|---|---|
| Secret | `LLM_API_KEY` | API key (bearer token for `openai_compat`) |
| Secret | `LLM_MODEL` | model name |
| Secret | `LLM_BASE_URL` | `openai_compat` base URL (optional, default `https://api.openai.com/v1`) |

Settings → Actions → General → Workflow permissions: **Read and write permissions** and **Allow GitHub Actions to
create and approve pull requests** (needed so the run can open pull requests).

### Manual runs

Actions → **Localise** → Run workflow:

| Input | Default | Notes |
|---|---|---|
| `pot_path` | `""` | POT under `pot/`; empty = latest changed `pot/*.pot` |
| `pot_version` | `""` | game version; empty = derived from the file name |
| `languages` | `""` | e.g. `ja`; empty = automatic (every existing language with work). On a manual **Run workflow**, naming a brand-new language here starts it. |
| `limit` | `0` | smoke test: only whole first chunks up to N entries |
| `translation_version` | `""` | output label; optional plain integer that must be strictly greater than every existing version in the workspace (empty = next integer). Legacy `vX.Y.Z` or lower values are rejected with an error. |
| `provider` | `openai_compat` | `fake` for a free offline run |
| `dry_run` | `false` | translate but never push or open PRs |
| `fix_msgid` | `""` | inline fix request: exact English `msgid`; set `languages` to exactly one language code |
| `fix_problem` | `""` | inline fix request: what is wrong / how it should read (optional with `fix_translation`) |
| `fix_translation` | `""` | inline fix request: exact replacement translation (optional; empty = let the model rewrite it) |

First real test: `provider: fake`, `dry_run: true` (no API calls, no changes), then a real run.

## The game's own Japanese

The POT carries `Japanese in the game: …` comments. Workspaces with `"game_japanese": true` (`ja`) take that line over
the model's translation on every run (`ndiv_loc.py game-ja`). The command keeps the source's face tag and whitespace,
drops voice directions, and writes spoken key names and callsign numbers as text. Entries with several game lines, a
lost number or a validator error keep their translation and are listed in `out/game_ja_report.txt`. An entry corrected
through a fix request is never overwritten.

## Fixing an existing string

Ad-hoc review notes ("this string looks wrong", optionally with the wording it should have) go through
the same pipeline as new POT entries. There are two capture methods:

1. **Fix-request file** — append an open request to `translations/ndiv_translation_<lang>/work/fix_requests.json`
   and push to `main`; the `Localise` workflow triggers on changes to that file:

   ```json
   {"requests": [{"id": "2026-12-18-001", "msgid": "Destroy %s targets",
                  "problem": "reviewer says this reads wrong", "translation": null, "status": "open"}]}
   ```

   `msgid` is the exact English source (stable across POT versions, not the POT index). Set
   `translation` to apply an explicit replacement verbatim, or leave it `null` to have the model
   retranslate with the current translation + `problem` (validator feedback still retries it).
   The `.opencode/skills/ndiv-fix-string/` skill helps an agent locate the `msgid` and write the request.

2. **Inline manual dispatch** — Actions → **Localise** → Run workflow with `languages=<one code>` (e.g. `ja`),
   `fix_msgid`, optional `fix_problem` and/or `fix_translation`. Nothing is committed by hand; the fix and
   its report land in the pull request.

What the run does:

- `plan` counts open requests (and an inline request) as work and schedules the language even when there are
  0 pending POT entries and 0 validation errors. Fix requests do not bypass the new-language manual-start gate.
- Explicit fixes and accepted model fixes are applied through `repair-map` (so the validator checks them) to
  the existing unit, then the normal export/validate/validation-repair flow runs.
- A fix that fails validation or lookup keeps the **old** translation, is reported as unresolved with the
  reason, and makes the run `failed` (draft PR) until the request is fixed or removed. A clean fix bumps the
  integer `translation_version` and produces a ready PR.
- Applied file requests are marked `"status": "applied"` with `applied_version` and `applied_by`
  (`explicit` or `model`); unresolved ones stay `open` with an `error`. Inline requests are recorded in the
  report/PR body only. The PR report has a **Fix requests** section (old → new, unresolved reasons).

### User issue intake

`.github/ISSUE_TEMPLATE/localisation-fix.yml` is the public issue form: screenshots of the in-game
text and a list of what looks wrong, both required. The reporter doesn't pick a language or locate the string. Issues are an **intake
queue only** — a human reviews every request, then asks an agent to process it using
`.opencode/skills/ndiv-fix-issue/` (which locates the string from the screenshot/text and submits it via one of
the two capture methods above). Issues are never passed to the translation workflow automatically.

## Releases

To publish a release, run **Actions → Prepare release → Run workflow**. It builds the release files as a check and
opens or updates a PR into `release` that lists every language and its version. Review and merge that PR. Do not open a
`main` → `release` PR by hand: earlier release PRs were squashed, so git reports conflicts. The prepared PR branch
(`prepare-release`) holds exactly the files of `main` and cannot conflict.

**Release notes:** before merging, edit the PR description and type them in English under the `## Release notes`
heading, above the language table. Running Prepare release again keeps them. On merge they are translated with the
`LLM_*` secrets, take the place of the "AI-generated translations" text in every language of the GitHub release (the
installation steps stay) and are posted to Discord. The translations are not reviewed first. With nothing under the
heading, the release has the usual text and no notes.

**Discord:** the repository secret `DISCORD_WEBHOOK_URL` is the webhook. To post into a thread, end it with
`?thread_id=<thread id>`. The message lists version changes since the last release, the notes in every language and
the release link. If only the `notify` job fails, use **Re-run failed jobs**; it posts again without making a second
release. If some of a multi-part message was already posted, those parts are posted twice.

Merging to the `release` branch runs the **Release**
workflow (`.github/workflows/release.yml`). It publishes one GitHub release containing every
available language — an enabled workspace with a translated catalogue:

- **Tag and title:** the current unix timestamp, e.g. tag `1766123456` and title
  `NDIV 0.7.7 translations 1766123456`. There is no shared `vN` because each language advances
  its own `translation_version` independently.
- **Assets:** one `<lang>_<translation_version>.zip` per language (e.g. `ja_2.zip`,
  `zh_TW_2.zip`), each containing that language's in-game `.po` file named by `install_filename`
  (`日本語_2.po`, `繁體中文_2.po`).
- **Notes:** English notice and installation steps, followed by the translated notice and
  installation steps from `.github/release_notes/<lang>.md` for every included language, then the
  file list. The notes use `{game_version}` for the newest `pot/ndiv-*.pot`.

`runner/release.py` builds the notes, title and assets (dry run:
`python -m runner.release prepare --repo . --tag 1700000000 --out-dir .release`), and the workflow
passes them to `gh release create`. A new language needs `.github/release_notes/<lang>.md` before
its first release; `tests/test_release.py` fails in CI for any enabled workspace missing one.

## Languages

A language exists if `translations/ndiv_translation_<lang>/work/config.json` exists in this repo. Present workspaces:

| Language | Folder | State |
|---|---|---|
| Japanese (`ja`) | `translations/ndiv_translation_ja/` | translated, enabled |
| Traditional Chinese (`zh_TW`) | `translations/ndiv_translation_zh_TW/` | translated, enabled |
| Latin (`la`) | `translations/ndiv_translation_la/` | translated, **disabled** (not translated or released) |
| Russian (`ru`) | `translations/ndiv_translation_ru/` | translated, enabled |
| Brazilian Portuguese (`pt_BR`) | `translations/ndiv_translation_pt_BR/` | translated, **disabled** (not translated or released) |
| Spanish (`es`) | `translations/ndiv_translation_es/` | translated, enabled |
| German (`de`) | `translations/ndiv_translation_de/` | ready, enabled; first manual run pending |
| French (France) (`fr`) | `translations/ndiv_translation_fr/` | ready, enabled; first manual run pending |
| Canadian French (`fr_CA`) | `translations/ndiv_translation_fr_CA/` | translated, **disabled** (not translated or released) |
| Polish (`pl`) | `translations/ndiv_translation_pl/` | translated, **disabled** (not translated or released) |
| Ukrainian (`uk`) | `translations/ndiv_translation_uk/` | translated, **disabled** (not translated or released) |
| Vietnamese (`vi`) | `translations/ndiv_translation_vi/` | translated, enabled |

Setting `"enabled": false` in a workspace's `work/config.json` stops its translation runs (including fix requests
and manual dispatches) and leaves it out of releases. The files stay in the repository; set it back to `true` to resume.

To add a new language, use the project skill in `.opencode/skills/ndiv-add-language/` (OpenCode loads it
automatically when asked to add a language). `scripts/new_language.py` scaffolds the workspace from bundled
templates; `work/profile.json`, `work/glossary.md` and the language-specific parts of `work/config.json` must
then be completed (see its `SKILL.md` and `references/`); `scripts/verify_language.py` checks the scaffold with
`runner plan` plus an offline fake-provider run on a temporary copy. New scaffolds start with `"enabled": false`
in `work/config.json`: `plan` still reports them, but the workflow's translate matrix skips them until the flag is
flipped to `true`, so a POT push never translates a language with draft documents.

### New languages require a manual start

`runner/plan.py` marks a workspace as `is_new` when its `out/<lang>.po` has no translated
entry yet. New languages are kept out of the automatic matrix even after `enabled: true`:
a `pot/*.pot` push translates only languages that already have existing translations. To start a
new language:

1. Finish its documents and set `"enabled": true` in `work/config.json`; merge to `main`.
2. Run **Actions → Localise → Run workflow**, set `languages` to that language code (e.g. `es`) and
   run it. Only a `workflow_dispatch` with an explicit `languages` value passes `--start-new`
   to `plan`, so a manual dispatch with empty `languages` never starts new languages either.
3. Once its first translated commit is merged (so `out/<lang>.po` contains translations), later
   `pot/*.pot` pushes schedule it automatically like every other existing language.

`plan` still reports new languages in its summary table with
`skip (new language: manual start required; dispatch with languages=<code>)`.

A finished workspace needs `work/config.json`,
`profile.json`, `glossary.md`, `TRANSLATOR_BRIEF.md` and `speaker_map.md`; `out/<lang>.po` is written by the
first run. The CLI (`tools/ndiv_loc.py`) is shared at the repository root and runs
against any workspace with `--root translations/ndiv_translation_<lang>`; workspaces do not carry their own copy.

## Running locally

```bash
uv venv --python 3.12 && uv pip install -e ".[dev]"
python -m pytest -q

# what would run for a POT?
python -m runner plan --repo . --pot pot/ndiv-0.7.10.pot --pot-version 0.7.10 --out plan.json

# which new strings look like debug text or AI prompts? (advice only)
python -m runner triage --pot pot/ndiv-0.7.10.pot --against pot/ndiv-0.7.9.pot

# one language, offline, first chunk only, no push
python -m runner run --repo . --pot pot/ndiv-0.7.10.pot --lang ja --pot-version 0.7.10 \
    --provider fake --limit 50 --dry-run
```

Environment for real runs (flags `--model`, `--base-url`, `--provider` override them): `LLM_API_KEY`,
`LLM_MODEL`, `LLM_BASE_URL` (or `LLM_API_KEY_<LANG>`, `LLM_MODEL_<LANG>`, `LLM_BASE_URL_<LANG>`),
`LLM_CONCURRENCY`, `LLM_TEMPERATURE`, `GH_TOKEN` (for `gh` when publishing).

## What a run changes in a language workspace

Committed:

- `out/<lang>.po` — the translations. This is the only stored copy; `build` reads it back on the next run.
- `work/config.json` — `translation_version` bumped (plain strictly increasing integer: `2` → `3`); legacy
  `vM.m.p` values migrate through their patch number (`v1.0.2` → `3`), and existing numeric versions in
  `dist/`/`releases/` raise the baseline so a new output never reuses an old number.
- `work/fix_requests.json` — present only when fix requests exist; applied/unresolved requests update their
  `status`/`error`/`applied_version` fields in the pull request.

Scratch files, rebuilt by every run and ignored by git (model output and reports are attached to the workflow run):

- `data/source.pot` — copy of the POT being localised; `pot/` holds the originals.
- `work/units.json`, `work/chunks/`, `work/maps/`, `work/translations/` — entries, chunks, model output and batches.
- `out/validate_report.txt`, `out/consistency_report.txt` — reports.
- `dist/<po_language>_<version>.po` — deliverable for this release, named like the in-game file.

When working by hand, run `export` before the next `build`: `build` starts from `out/<lang>.po`.

Combined PR branch: `loc/combined/<game-version>`. While it is open, later runs for the same game version (a fix request,
a language that failed earlier, a new language) are added to it. After it is merged, the next run opens a new one.
A re-run or fix request keeps the translations and applied fixes that are not merged yet and only sends what is still
missing. It looks at the language branch first, then at the open combined PR. Merged and closed PRs are ignored.
If `collect` fails, use **Re-run failed jobs**: the language branches are kept until they are in the PR.
Labels `localisation` and `lang:<code>` are created and added (best effort).

## Repository layout

```
pot/                  ndiv-<version>.pot drop folder
tools/
  ndiv_loc.py         shared workspace CLI (build, chunks, import-map, repair-map, apply, export, validate, ...)
translations/
  ndiv_translation_ja/    Japanese workspace (binding glossary, profile, units, audit trail)
  ndiv_translation_zh_TW/ Traditional Chinese workspace
  ndiv_translation_la/    Latin workspace (disabled)
  ndiv_translation_ru/    Russian workspace
  ndiv_translation_pt_BR/ Brazilian Portuguese workspace (disabled)
  ndiv_translation_es/    Spanish workspace
  ndiv_translation_de/    German workspace
  ndiv_translation_fr/    French (France) workspace
  ndiv_translation_fr_CA/ Canadian French workspace (disabled)
  ndiv_translation_pl/    Polish workspace (disabled)
  ndiv_translation_uk/    Ukrainian workspace (disabled)
  ndiv_translation_vi/    Vietnamese workspace
.github/ISSUE_TEMPLATE/
  localisation-fix.yml    user fix-request issue form (screenshots + list of problems; human-reviewed intake)
.github/release_notes/
  <lang>.md               translated release notice + installation steps per language ({game_version} placeholder)
.opencode/skills/
  ndiv-add-language/      project skill for onboarding a new language (scaffold + verify scripts, templates, guides)
  ndiv-fix-string/        project skill: submit a fix request (fix_requests.json or inline dispatch)
  ndiv-fix-issue/         project skill: turn a reviewed fix-request issue into a fix request
runner/
  cli.py              python -m runner plan | run | triage
  plan.py             discover languages, count pending entries / fix requests in scratch copies, matrix + summary
  workspace.py        workspace access, shared tools/ndiv_loc.py subprocess wrapper, POT install, fix_requests.json
  pot.py              version derivation and bump
  prompt.py           static system prompt (brief, glossary, speaker map, profile, term checks) + batch payload
  batching.py         token-bounded batching inside a chunk
  translate.py        per-language pipeline, per-chunk repair/fallback loop, validation repair, fix requests
  placeholders.py     grammar-only placeholder classification (what a translation may drop)
  triage.py           lists new strings that look like non-player text
  providers/          base contract + JSON parser, openai_compat.py, fake.py
  models.py           result dataclasses
  report.py           markdown / JSON reports for PR body and job summary
  publish.py          git branch/commit/push per language, draft PR on non-updated status
  collect.py          one PR for all clean languages of a game version
  release_pr.py       opens the PR into the release branch
  announce.py         release notes from that PR, their translation, and the Discord announcement
  release.py          release branch helper: per-language .po zips, timestamp tag/title, multilingual notes
.github/workflows/    localise.yml (push POT -> plan -> translate -> collect -> PR), prepare-release.yml (manual: open the PR into release), release.yml (push to release -> GitHub release), ci.yml (tests)
tests/                pytest suite: fixture POTs, fixture workspace, fake provider, real tools/ndiv_loc.py
```

## Credits

- **Iggor Gearsanov**: insight on the Russian translation, which led to the review of universe terms and callsigns.

## License

The automation code is MIT, see [LICENSE](LICENSE).

The MIT license does not cover the game's text or the translations of it:

- `pot/` is text from NEVER DIE IN VAIN, © Cigar-Frog Games, and other contributors. It keeps the game's own terms.
- The translations, glossaries and release files are offered under
  [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), as far as we have rights in them:
  free to use, change and share with credit, not to sell.
- Xinba's text, and Muv-Luv names and designs, belong to their owners and are not licensed here.

This is an unofficial, non-commercial fan project.

Note on running it yourself: translation runs call an LLM API and are billed to the `LLM_API_KEY` you supply.
A full translation of one language costs up to about **$1**; an update for a new game version costs roughly
**$0.30–$0.50** per language.
