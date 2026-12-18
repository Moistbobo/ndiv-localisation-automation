# NDIV localisation automation

Push a new `ndiv.pot` to `pot/` → GitHub Actions translates it with AI, one pipeline per language → the updated workspace and the rendered `.po` come back as a pull request in this same repository.

Everything lives here: the runner, the language workspaces (`ndiv_translation_<lang>/`), the POT drop folder (`pot/`).

## Usage

1. Drop the new template as `pot/ndiv-<game-version>.pot` (e.g. `pot/ndiv-0.7.7.pot`) on `main`.
2. The **Localise** workflow runs:
   - **plan** — runs `build` in a scratch copy of every workspace, counts pending player entries per language, skips languages with 0 pending.
   - **translate** — one job per language with pending entries (matrix, `fail-fast: false`, concurrency group `loc-<lang>`, currently only `ja`):
     1. archive the outgoing `data/source.pot` to `data/archive/ndiv-<sha12>.pot`, install the new POT
     2. `build` → `chunks` (only new/changed msgids are pending; unchanged ones keep their translations)
     3. per chunk: LLM batch → `work/maps/<chunk>.json` → `import-map`; validator errors go back to the model (≤3 rounds)
     4. `apply --batch <this run's batches>` → `export` → `validate --complete` → `consistency`
     5. bump `translation_version` → `ndiv_translation_<lang>/dist/<po_language>_<version>.po`
     6. commit the workspace on branch `loc/<lang>/<game-version>`, open/update the PR
3. Review and merge the language PR. Artifacts on the run hold the report, `.po` and validation output.

Run statuses:

| status | meaning | PR |
|---|---|---|
| `updated` | every player entry translated, `validate --complete` has 0 errors | ready PR |
| `partial` | `--limit` smoke run or untranslated entries remain | draft PR |
| `failed` | a chunk's provider call failed or validation reported errors | draft PR with report |
| `up_to_date` | nothing pending for this POT | no branch, no PR |

If an entry still fails validation after the repair rounds, the runner keeps the **English source unchanged** for
that entry so the batch imports and lists it under "fell back to English (needs review)" in the PR. A provider
outage instead fails the chunk and yields a draft PR with the error.

### Repository settings

Settings → Secrets and variables → Actions (in **this** repository):

| Kind | Name | Value |
|---|---|---|
| Secret | `LLM_API_KEY` | API key for the OpenAI-compatible endpoint |
| Secret | `LLM_MODEL` | model name |
| Secret | `LLM_BASE_URL` | base URL (optional, default `https://api.openai.com/v1`) |

Settings → Actions → General → Workflow permissions: **Read and write permissions** and **Allow GitHub Actions to
create and approve pull requests** (needed so the run can open the language PR).

### Manual runs

Actions → **Localise** → Run workflow:

| Input | Default | Notes |
|---|---|---|
| `pot_path` | `""` | POT under `pot/`; empty = latest changed `pot/*.pot` |
| `pot_version` | `""` | game version; empty = derived from the file name |
| `languages` | `""` | e.g. `ja`; empty = every `ndiv_translation_*` workspace in this repo |
| `limit` | `0` | smoke test: only whole first chunks up to N entries |
| `translation_version` | `""` | output label; empty = patch bump (`v1.0.1` → `v1.0.2`) |
| `provider` | `openai_compat` | or `fake` for a free offline run |
| `dry_run` | `false` | translate but never push or open PRs |

First real test: `provider: fake`, `dry_run: true` (no API calls, no changes), then a real run.

## Languages

A language exists if `ndiv_translation_<lang>/work/config.json` exists in this repo. Currently: **Japanese only**
(`ndiv_translation_ja/`, 12,406 player entries). To enable another language, add its workspace folder
(`work/config.json`, `profile.json`, `glossary.md`, `TRANSLATOR_BRIEF.md`, `speaker_map.md`, `units.json`,
`tools/ndiv_loc.py`, `data/source.pot`). The existing workspaces from `ndiv_localisations` can be copied in as-is.

## Running locally

```bash
uv venv --python 3.12 && uv pip install -e ".[dev]"
python -m pytest -q

# what would run for a POT?
python -m runner plan --repo . --pot pot/ndiv-0.7.7.pot --pot-version 0.7.7 --out plan.json

# one language, offline, first chunk only, no push
python -m runner run --repo . --pot pot/ndiv-0.7.7.pot --lang ja --pot-version 0.7.7 \
    --provider fake --limit 50 --dry-run
```

Environment for real runs (flags `--model`, `--base-url`, `--provider` override them): `LLM_API_KEY`,
`LLM_MODEL`, `LLM_BASE_URL` (or `LLM_API_KEY_<LANG>`, `LLM_MODEL_<LANG>`, `LLM_BASE_URL_<LANG>`),
`LLM_CONCURRENCY`, `LLM_TEMPERATURE`, `GH_TOKEN` (for `gh` when publishing).

## What a run changes in a language workspace

- `data/source.pot` — replaced; outgoing POT archived as `data/archive/ndiv-<sha12>.pot`.
- `work/units.json` — rebuilt by `build`; unchanged msgids keep their translations.
- `work/chunks/`, `work/maps/`, `work/translations/` — the new run's chunks, maps and batches (audit trail).
  Old `tr_*` batches stay for history; `apply` uses `--batch` restricted to this run's files so stale indices
  from earlier POT versions cannot break it.
- `out/<lang>.po`, `out/validate_report.txt`, `out/consistency_report.txt` — rendered catalogue and reports.
- `dist/<po_language>_<version>.po` — deliverable for this release, named like the in-game file.
- `work/config.json` — `translation_version` bumped.

PR branch: `loc/<lang>/<game-version>`, reused on re-runs of the same POT so a fixed re-run updates the open PR.
Labels `localisation` and `lang:<code>` are created and added (best effort).

## Repository layout

```
pot/                  ndiv-<version>.pot drop folder
ndiv_translation_ja/  Japanese workspace (binding glossary, profile, units, audit trail)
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
.github/workflows/    localise.yml (push POT -> plan -> translate -> PR), ci.yml (tests)
tests/                pytest suite: fixture POTs, fixture workspace, fake provider, real ndiv_loc.py
```

## Updating the vendored test copy of `ndiv_loc.py`

The runner executes the workspace's own `tools/ndiv_loc.py`; only the test fixture carries a copy. Refresh it from
a workspace when the CLI changes and rerun `python -m pytest -q`.

## Roadmap

- **Knowledge bank** (`knowledge/` distilled lore cards, entity lookup, file-context cards, gap report in PRs),
  built separately from the Muv-Luv Codex; only the distilled, cited bank would be committed here.
- **LLM QA/fix pass** generating `zz_fixes` batches from consistency findings before publishing.
- Reuse hints for changed msgids (previous translation suggested to the model).
- Add the remaining language workspaces (`zh_TW`, `zh_CN`).
