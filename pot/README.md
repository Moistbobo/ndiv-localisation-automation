# POT drop folder

Push a new game template here as `ndiv-<game-version>.pot` (for example `ndiv-0.7.7.pot`).
The version is read from the file name, so the name must contain it.

Pushing it to `main` triggers `.github/workflows/localise.yml`:

1. `plan` — every `translations/ndiv_translation_<lang>/` workspace in this repository is checked for pending entries.
   Languages with nothing new are skipped.
2. `translate` — one job per enabled language with work: the new POT replaces `data/source.pot`, only
   new/changed msgids are translated by the AI, results are merged, validated and rendered.
3. `collect` — one pull request (`loc/combined/<game-version>`) is opened or updated with every clean language, including
   `translations/ndiv_translation_<lang>/out/<lang>.po`. The versioned `<po_language>_<version>.po` is
   attached to the workflow run as an artifact.

Manual runs (Actions → **Localise** → Run workflow) let you pick `languages`, a `limit` for smoke tests,
`provider: fake` for a free offline run, and `dry_run` to skip pushing.

Workflow secrets (Settings → Secrets and variables → Actions → this repository):

- `LLM_API_KEY`
- `LLM_MODEL`
- `LLM_BASE_URL` (optional; defaults to `https://api.openai.com/v1`)
