# Canadian French (fr_CA) translation workspace

Never Die in Vain localisation workspace, driven by the `Localise` GitHub Actions workflow.
See the repository `README.md` for the pipeline; this folder holds everything the runner needs.

## Status

- **Ready for translation — enabled, awaiting the first manual start.** There are no translated entries yet, so a POT push
  skips this language. Start it once with **Actions → Localise → Run workflow** and `languages=fr_CA` (optionally `limit`
  and `dry_run`); after the first translated PR merges, later POT pushes update it automatically.

## Contents

| Path | Purpose |
|---|---|
| `work/config.json` | language settings, names, term checks, `translation_version` |
| `work/profile.json` | mechanical validator/prompt rules (question mark, script, accents, transliteration traps) |
| `work/glossary.md` | binding terminology and style guide fed to the model |
| `work/speaker_map.md` | speaker code to character/gender map (language-neutral) |
| `work/TRANSLATOR_BRIEF.md` | translator instructions fed to the model |
| `out/fr_CA.po` | the committed translations; not present until the first run |
| `data/`, `work/units.json`, `work/chunks/`, `work/maps/`, `work/translations/`, `dist/` | scratch files of a run, not committed |
