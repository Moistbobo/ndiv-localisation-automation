# Brazilian Portuguese (pt_BR) translation workspace

Never Die in Vain localisation workspace, driven by the `Localise` GitHub Actions workflow.
See the repository `README.md` for the pipeline; this folder holds everything the runner needs.

## Status

- **Translated and enabled.** POT pushes to `main` update this workspace automatically and releases include it.

## Contents

| Path | Purpose |
|---|---|
| `work/config.json` | language settings, names, term checks, `translation_version` |
| `work/profile.json` | mechanical validator/prompt rules (question mark, script, accents, transliteration traps) |
| `work/glossary.md` | binding terminology and style guide fed to the model |
| `work/speaker_map.md` | speaker code to character/gender map (language-neutral) |
| `work/TRANSLATOR_BRIEF.md` | translator instructions fed to the model |
| `out/pt_BR.po` | the committed translations |
| `data/`, `work/units.json`, `work/chunks/`, `work/maps/`, `work/translations/`, `dist/` | scratch files of a run, not committed |
