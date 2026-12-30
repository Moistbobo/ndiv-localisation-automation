# Indonesian (id) translation workspace

Never Die in Vain localisation workspace, driven by the `Localise` GitHub Actions workflow.
See the repository `README.md` for the pipeline; this folder holds everything the runner needs.

## Status

- **Ready to translate.** `work/glossary.md`, `work/profile.json` and `work/config.json` are filled for
  Indonesian (Modern Standard Indonesian, Latin names unchanged, BETA/TSF universe terms in English),
  and `"enabled": true` schedules the language for POT updates. A new language still needs one manual
  start: run **Actions → Localise → Run workflow** with `languages=id`; after the first translated PR
  merges, later POT pushes update it automatically.
- `translation_version` starts at `0`, so the first deliverable is `Bahasa Indonesia_1.po`.

## Contents

| Path | Purpose |
|---|---|
| `work/config.json` | language settings, names, term checks, `translation_version` |
| `work/profile.json` | mechanical validator/prompt rules (question mark, script, accents, transliteration traps) |
| `work/glossary.md` | binding terminology and style guide fed to the model |
| `work/speaker_map.md` | speaker code to character/gender map (language-neutral) |
| `work/TRANSLATOR_BRIEF.md` | translator instructions fed to the model |
| `out/id.po` | the committed translations; not present until the first run |
| `data/`, `work/units.json`, `work/chunks/`, `work/maps/`, `work/translations/`, `dist/` | scratch files of a run, not committed |

## Before the first translation run

1. Review `work/glossary.md` (terminology, ranks, names policy, tone).
2. Review `work/profile.json` and `work/config.json` (`names`, `terms`, `keep_latin`).
3. Verify the scaffold: `python .opencode/skills/ndiv-add-language/scripts/verify_language.py id`

The first real run translates the whole catalogue for this language; consider starting with the workflow's
`limit` input so a partial draft PR gives you a reviewable sample first.
