# Japanese (ja) translation workspace — Never Die in Vain 0.7.6

Translation complete. `work/units.json` has 12,691 entries: **12,392 player-facing, all translated**, and 299
left English by design (`dev`, `ai_prompt`, `internal`, `name`). All 36 chunks are `DONE`; the translated
catalogue is installed as `0.7.6/user-dropbox/???_v1.0.1.po`.

## Current state

- Active file naming: the requester's versioned convention, `???_v1.0.1.po`. `work/config.json` stores
  `install_filename` as `???_{version}.po` and `translation_version` as `v1.0.1`; `install --version v1.0.1`
  writes that exact file. `work/config.json` also sets `po_language` to `日本語`, so the PO `Language:`
  header and the settings language-menu label are `日本語`. Never rename it to `ja.po` or touch any other existing `.po`.
- `data/source.pot` is an unchanged copy of the 0.7.6 kit POT.
- `work/profile.json` — `ja` profile: full-width `？` for questions written in Japanese, Japanese target-script
  check, no case/accent rules.
- `work/config.json` — filled Japanese term/name regexes, `keep_latin`, and **33** `placeholder_exceptions`:
  the ten seeded English grammar-placeholder indices plus the plural/verb `%s` suffixes (and `{THEM}` at 10871)
  rewritten during translation.
- `work/glossary.md` — Japanese style guide, names policy, ranks, full terminology tables and voice notes.
- `work/TRANSLATOR_BRIEF.md` — generic brief plus the Japanese notes at the end.
- `work/speaker_map.md` — speaker codes and character genders.
- `work/chunks/` — 36 non-overlapping chunks covering all 12,392 player-facing entries; all `DONE`.
- `work/maps/`, `work/translations/` — all 36 chunk maps/batches, plus `zz_fixes.json` (30 cross-chunk
  consistency corrections).
- `out/ja.po` — generated catalogue, 2,996,264 bytes, `Language: 日本語`.
- `releases/ja_v1.0.1.po` — archive copy matching the installed file.

## QA result

- `validate --complete`: `player-facing: 12392 / 12392 translated; left English by design: 299`,
  **`errors: 0`**, 756 warnings (intentional identical names/acronyms/internal keys/debug strings, or
  Latin-only fragments). No `Japanese script in source was dropped` warnings.
- `consistency`: 687 `identical` findings (proper names, acronyms, key legends, internal keys, debug strings
  and format fragments) plus **1 explained `term` finding**: index 12285 `Hive Mind` is a BETA-BASH card attack
  name rendered `集合精神` (collective mind), not the physical Hive (`巣`). No dropped name/latin-term findings.
- `zz_fixes.json`: 30 fixes — harmonised `TSF`/`RTB`/`FARP` and `GUN SWEEPER` / `HEAVY SWEEPER` /
  `STORM VANGUARD` to the glossary/Latin forms, restored `Frog` and the nickname `Rabbit` in Latin, kept the
  fixed bilingual labels `BETA-BASH  /  ベータバッシュ` and `PEEPMASTER  /  ピープマスター` intact, and changed
  the pause-menu `RESUME` / `P  resume` labels from `再開` to the more natural `ゲームに戻る`.
- Installed: `0.7.6/user-dropbox/???_v1.0.1.po`, SHA-256 matches `out/ja.po` and `releases/ja_v1.0.1.po`.
  The Greek `el_v1.0.0.po` was not touched.

## Binding decisions

- Language/variety: Modern Standard Japanese (`ja`); active game file must be `0.7.6/user-dropbox/???_v1.0.1.po`.
- Names: all proper names, callsigns, places, units, operations, model names and brands stay in Latin exactly as
  in the English source. Do not convert them into kanji or katakana. Ranks/titles/descriptive words are
  translated; countries use normal Japanese names.
- Source Japanese in the POT (`FLIGHT 2  /  第2小隊`, `TACTICAL BRIEFING  作戦説明`, `光線級`, bilingual
  subtitles) is game text, not decoration. Keep it; for a fixed bilingual UI label whose Japanese half is
  already correct, the Japanese half alone is acceptable. For `Japanese\nEnglish` story lines keep the Japanese
  line and translate the English line.
- Keep English: AI system prompts, developer diagnostics, bug/crash reports, protocol strings, shader code and
  internal lookup keys.
- Terminology: `wing` = 編隊, `flight` = 小隊, `sortie` = 出撃, `mission` = 任務, `operation` = 作戦;
  `Laser-class` = 光線級, `Destroyer-class` = 要撃級, `Hive` = 巣. Full tables are in `work/glossary.md`.
- Do not translate English grammar placeholders (`{her}`, `{them}`, `{their}`, `{HAS}`, `{THEY}`, `{s}`) or glue
  Japanese characters to an English plural `%s`. Rewrite them out and add the index to `placeholder_exceptions`.

## Commands

Run from the repository root (the CLI is shared across all language workspaces):

```powershell
python tools\ndiv_loc.py --root translations\ndiv_translation_ja status
python tools\ndiv_loc.py --root translations\ndiv_translation_ja import-map <chunk>
python tools\ndiv_loc.py --root translations\ndiv_translation_ja apply
python tools\ndiv_loc.py --root translations\ndiv_translation_ja export
python tools\ndiv_loc.py --root translations\ndiv_translation_ja validate --complete
python tools\ndiv_loc.py --root translations\ndiv_translation_ja consistency
python tools\ndiv_loc.py --root translations\ndiv_translation_ja install --version v1.0.1
```

Workflow reference: `../.agents/skills/ndiv-localisation/SKILL.md` and
`references/cjk-notes.md` in the same skill folder.

## Known limitations

- AI lounge prompts and AI chat remain English by design; AI chat may reply in English unless prompted in
  Japanese.
- A few POT strings are drawn raw in the game instead of through `tr()` (reported upstream: tutorial key banner,
  mission objective/key/note hints, PLAYTESTING composite mission names, lounge sortie announcement). They stay
  English until the game routes them through `tr()`; the composite PLAYTESTING names are not in the POT at all.
- English plural/verb `%s` suffixes cannot form Japanese endings; those entries were rewritten and exempted.
- In-game smoke test still needed: **SETTINGS > GAMEPLAY > LANGUAGE** lists the language, glyphs and full-width
  punctuation render without tofu, HUD/settings rows do not clip, English fallback works, and switching back to
  English works. The player files in `0.7.6/user-dropbox/` must not be renamed or deleted.
