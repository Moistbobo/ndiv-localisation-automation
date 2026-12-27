# Vietnamese (vi) translation workspace

Never Die in Vain localisation workspace, driven by the `Localise` GitHub Actions workflow.
See the repository `README.md` for the pipeline; this folder holds everything the runner needs.

## Status

- **Translated and enabled.** 15,931 / 15,931 player entries in the automation's 0.7.12 catalogue are
  translated; 376 entries are left English by design (`dev`, `ai_prompt`, `internal`, `name`).
- Committed catalogue: `out/vi.po` (UTF-8, `Language: Tiếng Việt`, `Plural-Forms: nplurals=1; plural=0;`,
  `translation_version: "1"`, install filename `Tiếng Việt_1.po`).
- POT pushes to `main` update this workspace automatically, and releases include it.
- `validate --complete`: errors 0, warnings 1,109 (intentional identical names/acronyms/debug strings,
  dropped English grammar placeholders, and long-UI notices).
- No consistency errors; remaining term findings are documented in the source workspace (generic senses
  of *flight/wing/sortie/mission/operation*).

## Contents

| Path | Purpose |
|---|---|
| `work/config.json` | language settings, names, term checks, `plural_forms` (`nplurals=1`), `translation_version` |
| `work/profile.json` | mechanical validator/prompt rules for Vietnamese |
| `work/glossary.md` | binding terminology and style guide fed to the model |
| `work/speaker_map.md` | speaker code to character/gender map |
| `work/TRANSLATOR_BRIEF.md` | translator instructions fed to the model, including Vietnamese notes |
| `out/vi.po` | the committed translations |
| `data/`, `work/units.json`, `work/chunks/`, `work/maps/`, `work/translations/`, `dist/` | scratch files of a run, not committed |

## Notes

- Proper names, callsigns, places, units, missions and model names stay in Latin; ranks/titles and
  descriptive words are translated. ASCII `?` is used for questions; ALL-CAPS labels keep full Vietnamese
  diacritics.
- English grammar placeholders and English plural `%s` suffixes are rewritten out in natural Vietnamese.
- AI system prompts, developer diagnostics and internal keys remain English by design.
- In-game smoke test still needed: **Settings > Gameplay > Language** lists `Tiếng Việt`, diacritics render
  correctly, HUD/settings rows do not clip, and English fallback works.
