# NDIV localisation automation

Push a new `ndiv.pot` → the localisations repo runs one translation pipeline per language → each language opens its own pull request.

This repository is the standalone runner behind that flow. It does not hold the translations: it is called as a reusable GitHub Actions workflow by [`Moistbobo/ndiv_localisations`](https://github.com/Moistbobo/ndiv_localisations) and drives each workspace's own `tools/ndiv_loc.py`.

## How it works

```
push pot/ndiv-0.7.7.pot to ndiv_localisations
        │
        ▼
caller workflow  (.github/workflows/localise.yml, from examples/caller-localise.yml)
        │  uses: Moistbobo/ndiv-localisation-automation/.github/workflows/localise.yml@v1
        ▼
plan        find ndiv_translation_*/ workspaces, run `build` in scratch copies,
            count pending player entries per language → matrix (languages with 0 pending are skipped)
        │
        ▼
translate   one matrix job per language (fail-fast: false, concurrency group loc-<lang>)
            1. archive outgoing POT → data/archive/ndiv-<sha12>.pot, install the new POT
            2. build → chunks                     (only new/changed msgids are pending)
            3. per chunk: LLM batch → work/maps/<chunk>.json → import-map
                          validator errors go back to the model (≤3 rounds)
                          entries still failing fall back to the English source and are reported
            4. apply --batch <this run's batches> → export → validate --complete → consistency
            5. bump translation_version → dist/<po_language>_<version>.po
            6. branch loc/<lang>/<game-version>, commit the workspace, create/update the PR
        │
        ▼
PR per language   normal PR when everything translated and valid;
                  draft PR (with the report) when partial or validation failed
```

The runner never runs `install` and never writes to `user-dropbox/`. `install_dir` in the workspace config is ignored.

### Run statuses

| status | meaning | PR |
|---|---|---|
| `updated` | every player entry translated, `validate --complete` has 0 errors | ready PR |
| `partial` | `--limit` smoke run or untranslated entries remain | draft PR |
| `failed` | a chunk's provider call failed or validation reported errors | draft PR with report |
| `up_to_date` | nothing pending for this POT | no branch, no PR |

A failed language job does not stop the other languages (`fail-fast: false`).

## Setting it up

### 1. Tag this repository

The caller pins `@v1`. Create or move the tag whenever the workflow changes:

```bash
git tag -f v1 && git push -f origin v1
```

### 2. Add the caller workflow to `ndiv_localisations`

Copy [`examples/caller-localise.yml`](examples/caller-localise.yml) to `ndiv_localisations/.github/workflows/localise.yml`, create a `pot/` folder, and push a POT as `pot/ndiv-<version>.pot`.

Repository settings in `ndiv_localisations`:

| Kind | Name | Value |
|---|---|---|
| Secret | `LLM_API_KEY` | API key for the OpenAI-compatible endpoint |
| Secret | `AUTOMATION_TOKEN` | only if this automation repo is **private**: a fine-grained token with read-only Contents access to `Moistbobo/ndiv-localisation-automation`. Not needed when it is public |
| Variable (or secret) | `LLM_MODEL` | model name, e.g. `anthropic/claude-sonnet-4.5` — variables are preferred; secrets with the same names work too |
| Variable (or secret) | `LLM_BASE_URL` | base URL, e.g. `https://openrouter.ai/api/v1` |

All of these belong in **`ndiv_localisations`** (the repo the caller workflow runs in), never in the automation repo —
workflows cannot read another repository's secrets or variables.

The caller's workflow needs `contents: write`, `pull-requests: write` and `issues: write`; the reusable workflow cannot exceed those.

The **Run workflow** button lives in `ndiv_localisations` (the caller has `workflow_dispatch`). The reusable
`Localise (reusable)` workflow in this repo is `workflow_call`-only and has no button of its own.

### 3. Smoke test before spending money

Actions → **Localise** → Run workflow:

- `languages: zh_CN`
- `limit: 50`
- `provider: fake` (offline, deterministic, no API calls, no secret needed)
- `dry_run: true` (nothing pushed)

Then drop `dry_run` / `provider: fake` for the first real run, still with a small `limit`.

## Reusable workflow inputs

| Input | Default | Notes |
|---|---|---|
| `pot_path` | `""` | POT in the caller repo; empty = latest changed `pot/*.pot` |
| `pot_version` | `""` | game version; empty = derived from the file name (`ndiv-0.7.7.pot` → `0.7.7`) |
| `languages` | `""` | e.g. `"ja zh_TW"`; empty = every `ndiv_translation_*` workspace |
| `limit` | `"0"` | translate only whole first chunks up to N entries; 0/empty = all. String input on purpose: a dispatch number expression passed into a number-typed input makes GitHub drop the call |
| `translation_version` | `""` | override output label; empty = patch bump (`v1.0.1` → `v1.0.2`) |
| `dry_run` | `false` | translate locally, never push or open PRs |
| `provider` | `openai_compat` | or `fake` |
| `model`, `base_url` | `""` | model name and OpenAI-compatible base URL |
| `base_branch` | `main` | target branch of the language PRs |
| `max_parallel` | `3` | language jobs at once |
| `concurrency` | `3` | chunks translated at once inside a language job |
| `max_repair_rounds` | `3` | validator-feedback repair rounds per chunk |
| `automation_repo`, `automation_ref` | `Moistbobo/ndiv-localisation-automation`, `v1` | where to check out the runner from |

Secret: `LLM_API_KEY` (optional in the workflow definition so `provider: fake` works without it).

## Running locally

```bash
uv venv --python 3.12 && uv pip install -e ".[dev]"
python -m pytest -q

# what would run for a new POT?
python -m runner plan --repo ../ndiv_localisations --pot ../ndiv_localisations/pot/ndiv-0.7.7.pot --out plan.json

# one language, offline, first chunk only, no push
python -m runner run --repo ../ndiv_localisations --pot ../ndiv_localisations/pot/ndiv-0.7.7.pot \
    --lang zh_CN --provider fake --limit 50 --dry-run
```

Environment for real runs (flags `--model`, `--base-url`, `--provider` override them):

| Variable | Purpose |
|---|---|
| `LOC_PROVIDER` | `openai_compat` (default) or `fake` |
| `LLM_API_KEY` (or `LLM_API_KEY_<LANG>`) | API key |
| `LLM_BASE_URL` (or `LLM_BASE_URL_<LANG>`) | base URL, default `https://api.openai.com/v1` |
| `LLM_MODEL` (or `LLM_MODEL_<LANG>`) | model name |
| `LLM_CONCURRENCY` | chunks in parallel, default 3 |
| `LLM_TEMPERATURE` | optional sampling temperature |
| `GH_TOKEN` | token used by `gh` when publishing (Actions sets it automatically) |

## What a language run changes in the workspace

- `data/source.pot` — replaced by the new POT; the outgoing POT is archived as `data/archive/ndiv-<sha12>.pot`.
- `work/units.json` — rebuilt by `build`; unchanged msgids keep their translations.
- `work/chunks/`, `work/maps/`, `work/translations/` — the new run's chunks, maps and batches (audit trail).
  Old `tr_*` batches stay in the repo for history; `apply` is called with `--batch` restricted to this run's
  files so stale indices from earlier POT versions cannot break it.
- `out/<lang>.po`, `out/validate_report.txt`, `out/consistency_report.txt` — rendered catalogue and reports.
- `dist/<po_language>_<version>.po` — the deliverable for this release, named like the in-game file.
- `work/config.json` — `translation_version` bumped.

PR branch: `loc/<lang>/<game-version>` (e.g. `loc/ja/0.7.7`), reused on re-runs of the same POT, so a fixed
re-run updates the open PR. PR labels `localisation` and `lang:<code>` are created (best effort) and added.

## Entry-level fallback

`import-map` requires every chunk index. If an entry still fails after the repair rounds, the runner keeps the
**English source unchanged** for that index so the batch imports, and lists it under "Entries that fell back to
English (needs a review)" in the PR body and report JSON. It is never silently accepted as translated.

A provider outage is different: if a batch call fails after retries, the whole chunk is marked failed, its batch
is not applied, and the language PR is a draft with the error.

## Repository layout

```
runner/
  cli.py              python -m runner plan | run
  plan.py             discover languages, count pending entries in scratch copies, matrix + markdown summary
  workspace.py        workspace access, ndiv_loc.py subprocess wrapper, POT install/archive
  pot.py              version derivation and bump
  prompt.py           static system prompt (brief, glossary, speaker map, profile, term checks) + batch payload
  batching.py         token-bounded batching inside a chunk
  translate.py        per-language pipeline and per-chunk repair/fallback loop
  providers/          base contract + JSON parser, openai_compat.py, fake.py
  models.py           result dataclasses
  report.py           markdown / JSON reports for PR body and job summary
  publish.py          git branch/commit/push, gh PR create/edit, draft on non-updated status
.github/workflows/    localise.yml (reusable), ci.yml (tests)
examples/             caller-localise.yml (copy into ndiv_localisations)
tests/                pytest suite: fixture POTs, fixture workspace, fake provider, real ndiv_loc.py
tests/fixtures/workspace/tools/ndiv_loc.py   pinned copy of the pipeline CLI used by the tests
```

## Updating the vendored `ndiv_loc.py`

The runner always executes the workspace's own `tools/ndiv_loc.py`; only the test fixture carries a copy.
When the skill's CLI changes, refresh the fixture copy:

```bash
cp ../ndiv_localisations/.agents/skills/ndiv-localisation/scripts/ndiv_loc.py tests/fixtures/workspace/tools/ndiv_loc.py
python -m pytest -q
```

## Roadmap

- **Knowledge bank** (`knowledge/` distilled lore cards, entity lookup, file-context cards, gap report in PRs).
  Planned separately from the Muv-Luv Codex source; only the distilled, cited bank would be committed here.
- **LLM QA/fix pass** generating `zz_fixes` batches from consistency findings before publishing.
- Reuse hints for changed msgids (previous translation suggested to the model).
