---
name: Add NDIV language
description: Use whenever the user wants to add, onboard or scaffold a new translation language (locale/workspace) in the ndiv-localisation-automation repository — e.g. "add a folder for Latin", "add French to the automation", "set up a new language workspace". Covers creating translations/ndiv_translation_<lang>/ (config.json, profile.json, glossary.md, TRANSLATOR_BRIEF.md, speaker_map.md, source.pot), filling profile/glossary/config, verifying with plan plus an offline fake-provider run, and committing without touching the runner or existing languages. Not for translating existing workspaces or changing the pipeline code.
---

# Add a new language workspace

A language exists in this repository when `translations/ndiv_translation_<lang>/work/config.json`
exists. The workflow's plan job discovers it, but a brand-new language (no translated entries yet)
is **not** translated by a `pot/*.pot` push: it must be started manually once via **Actions →
Localise → Run workflow** with `languages=<lang>` and `enabled: true`. That first run opens a PR
`loc/combined/<game-version>` (a `limit` run opens a draft on `loc/<lang>/<game-version>` instead); after it merges, later POT updates run automatically. Adding a
language is therefore a workspace-scaffolding task: no workflow, runner or test edits are needed.

Use the bundled scripts (paths below are relative to this skill directory):

- `scripts/new_language.py` — creates the workspace from the bundled templates (disabled until the
  draft documents are done).
- `scripts/verify_language.py` — checks the scaffold, runs `runner plan` and an offline
  fake-provider translation on a temporary copy.
- `assets/` — config template, generic profile, glossary/brief templates, speaker map, requirements.
- `references/profile-fields.md` — every `profile.json` / relevant `config.json` field and its effect.
- `references/glossary-guide.md` — how to fill `work/glossary.md` and keep it in sync with `config.json`.

Run all commands from the repository root with the environment's Python (the repo `.venv`, where
`polib`, `httpx` and `pytest` are installed).

## Workflow

### 1. Confirm the language inputs

Ask only for what you cannot infer; sensible defaults are in brackets.

- Language name (`Latin`) and code (`la`, matching `[a-z]{2,3}(_[A-Z]{2})?`).
- Script/variety and spelling standard (e.g. Classical vs Ecclesiastical Latin, macrons or none;
  Brazilian vs European Portuguese).
- Native/in-game language label for `po_language` [`<Name>`] and deliverable name pattern for
  `install_filename`, containing `{version}` [`{lang}_{version}.po`, e.g. `Latina_{version}.po`].
- Names policy [proper names, callsigns, units, operations, models and brands stay in Latin as in
  the source; ranks/titles/descriptive words translated; countries use normal target-language form].
- Universe terms [BETA class names, Hive, jump unit, Tactical Surface Fighter and callsigns, including pilots
  called by number, stay in English; the templates are prefilled this way].
- Core terminology for sortie/mission/operation/wing/flight, pilot/cadet, etc.
- Whether the user wants only the scaffold now or a completed, ready-to-translate workspace.
  If terminology decisions are not settled, leave `work/glossary.md` as a clear draft, say so in the
  hand-off, and do not run a real translation.

### 2. Scaffold the workspace

```powershell
.\.venv\Scripts\python.exe .opencode\skills\ndiv-add-language\scripts\new_language.py `
  --lang la --name Latin --po-language Latina --install-filename "Latina_{version}.po"
```

Options: `--pot <file>` (default newest `pot/ndiv-*.pot`), `--translation-version <label>`
(default `0`, so the first output is integer `1`), `--profile <path>` (default bundled generic
profile), `--force` (rewrite the scaffold of an existing workspace, keeping its translations), `--enabled` (skip the draft guard; normally you set `enabled: true` in step 3 instead). The
script refuses to overwrite an existing `work/config.json` without `--force`.

It creates:

```
translations/ndiv_translation_<lang>/
  work/config.json            language settings, 34 neutral names, keep_latin acronyms and universe
                              terms, terms [],
                              translation_version "0", enabled false
  work/profile.json           generic profile: names the language, notes = TODO
  work/glossary.md            template with {{LANGUAGE}}/{{LANG}} replaced, Status: draft
  work/TRANSLATOR_BRIEF.md    template with language name filled
  work/speaker_map.md         language-neutral speaker code map
  data/source.pot             scratch copy of the chosen POT (not committed)
  config.example.json, requirements.txt, README.md
```

`"enabled": false` is the draft guard: `runner plan` still reports the language (so
`verify_language.py` works), but `runner/plan.py`'s `github_matrix` skips it, so a `pot/*.pot` push
does not start a full-catalogue translation with draft documents. Existing workspaces without the
key default to enabled.

Do not hand-copy a different language's workspace: its `glossary.md`, `terms`, `profile.json`
and `out/`/`releases/` are language-specific. Never create `work/units.json` or maps by hand —
the runner's `build`/`chunks`/`apply` do that.

### 3. Complete the language documents

Read `references/glossary-guide.md` and `references/profile-fields.md` before filling them.

- **`work/profile.json`** — set `name`, `language`, `question_mark`, `forbid_ascii_question`,
  `accented_uppercase_chars`, `target_script_regex` / `target_script_name`,
  `transliteration_traps`, and replace the TODO in `notes` with the agreed register/script/
  punctuation rules. Key decision: `forbid_ascii_question` is only `true` for languages whose
  question mark is not `?` (e.g. Greek `;`, CJK `？`). For Latin-script languages it stays
  `false`; `target_script_regex` can stay `null` or a broad Latin range.
- **`work/glossary.md`** — replace the draft banner and fill the sections with the agreed
  decisions: style/register/gender policy, ranks table, core terminology tables (Game/UI and
  TSF/BETA/combat), language-specific special cases. Keep rules concise: the whole file is sent
  to the model on every batch.
- **`work/config.json`** — keep `lang`/`language_name`/`po_language`/`install_filename`/
  `translation_version` as set by the script; add `terms` entries (`{label, source, target}`
  regex rules) matching the glossary, adjust `names` only if the names policy differs from the
  default, and add any extra `keep_latin` acronyms. Leave `dev_ids`, `skip_name_ids`, `ndiv_076_rules`, `chunk_targets` alone. Once the documents
  are agreed, flip `"enabled": true` here so the workflow schedules the language.
- **`work/README.md`** — replace the "draft" status note with a short "ready" state once glossary,
  profile and config are complete and `enabled` is true.
- **`.github/release_notes/<lang>.md`** — add a translated copy of an existing release note (e.g.
  `pt_BR.md`): heading with the language name, the AI-translation notice and the installation steps,
  keeping `{game_version}`, `{asset_name}` and `{asset_url}`. Do this in the same change that enables
  the workspace: the Release workflow fails for any included language without this file (the same
  issue that broke the first `pt_BR`/`ru` release), and `tests/test_release.py` enforces it for every
  enabled workspace.

### 4. Verify

```powershell
.\.venv\Scripts\python.exe .opencode\skills\ndiv-add-language\scripts\verify_language.py la
```

The script prints the scaffold summary, the `runner plan` result (`pending` should equal the
number of player-facing entries, typically 12,406 for a full new language, with `translated=0`),
and runs an offline `--provider fake --limit 50 --dry-run` translation on a **temporary copy**
of the workspace (nothing in the real workspace changes and no network/API is used). It exits
non-zero on errors such as: missing files, `lang` mismatch, `install_filename` without
`{version}`, invalid `translation_version`, missing shared `tools/ndiv_loc.py`,
unreplaced `{{LANGUAGE}}`/`{{LANG}}` in the brief, `runner plan` failure, or smoke-run failure.

Warnings are for unfinished drafts (glossary still `draft`, `TODO` in profile notes, empty
`terms`) and for mismatches between those and `enabled` (enabled while documents still look
draft, or disabled while they look complete). Resolve them for a finished workspace; if the
user asked only for a scaffold, report which warnings remain and why — a scaffold should stay
`enabled: false` and keep its draft warnings. `--skip-smoke` skips the fake run; `--pot` picks
another POT.

Do not run a real-provider translation to verify a new language unless the user asks. When they
do, remember a full first run translates the whole catalogue (~12k entries, ~30-40 chunks) and
is much safer as several workflow runs with `limit` inputs (each produces a partial draft PR;
re-runs continue from pending entries) — see the timeouts below.

### 5. Commit

Stage only the new workspace directory and its `.github/release_notes/<lang>.md`, and commit in
repository style, e.g.:

```powershell
git add translations/ndiv_translation_la .github/release_notes/la.md
git commit -m "feat(loc): add Latin (la) workspace"
```

Never disable signing or override the author identity (`-c commit.gpgSign=false`, `-c user.name=...`,
`--no-gpg-sign`): commits must stay signed with the machine's configured SSH key. After committing,
confirm `git log -1 --format='%G? %GK'` starts with `G`.

Pushing this commit does **not** trigger translation: `Localise` only runs on pushes that touch
`pot/*.pot` (or manual dispatch). A brand-new language has no translated entries yet, so even with
`enabled: true` a POT push skips it (`is_new` gate in `runner/plan.py`). Start it manually once:
**Actions → Localise → Run workflow** with `languages=<lang>`. After the first translated commit
merges, later POT pushes schedule it automatically; a disabled draft stays out of the matrix
until someone flips `enabled`.

## Things to know about the first translation run

- **Every player entry is pending.** Unlike existing languages (which only see new/changed
  msgids), a new language translates the full catalogue. Chunks run with `LLM_CONCURRENCY=3`;
  the runner calls `apply` only after all chunks of the run finish. A job killed by GitHub's
  6-hour limit or a provider timeout cascade before that saves nothing. Prefer incremental
  workflow runs with `limit: 1000`-ish (draft PRs that keep accumulating) until the catalogue
  is done, or ask before adding `timeout-minutes`/timeout hardening to the workflow.
- **Shared model credentials.** All languages use the same `LLM_MODEL`/`LLM_API_KEY`/
  `LLM_BASE_URL` secrets unless the workflow is extended with per-language variables.
- **Version numbering.** With `translation_version: "0"`, the first deliverable is
  `dist/<install_filename with 1>` and `Localisation <lang> 1 (NDIV <game-version>)`; later runs
  bump the integer.
- **Validation.** The generic profile only enforces language-neutral checks until you add
  profile rules. Grammar-only placeholder drops (`%s` plural hack, `{her}`/`{them}`/`{HAS}` slots) in the
  finished catalogue are warnings; the runner sends other validator errors back to the model, falling back to English only after repair rounds fail.

## Boundaries

- Only add/edit files under `translations/ndiv_translation_<new-lang>/` and its
  `.github/release_notes/<new-lang>.md` (plus this skill or the repository README when the task asks for
  documentation). Do not edit the runner, workflow, or any existing language workspace (`ja`, `zh_TW`, ...).
- Do not read or modify the game's `NDIV.pck` or decompile game scripts; the POT is the source
  of truth.
- Do not leave a half-finished language committed without telling the user its glossary,
  profile or config is still a draft.
