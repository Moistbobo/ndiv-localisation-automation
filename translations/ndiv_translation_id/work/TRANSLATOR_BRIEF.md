# Translator brief — Indonesian localisation of Never Die in Vain

You are translating one assigned chunk of the game's player-facing text from English into **Indonesian**.
You work inside the localisation workspace (the folder that holds `work/config.json`, `work/units.json`).
Other translators handle every other chunk, so **do not edit `work/units.json`, `work/config.json`,
other chunks, other maps or other batch files**. Never run `apply`, `export` or `install`; a coordinator
does that after all chunks are in.

## Read first

1. `work/glossary.md` — binding terminology, names and tone for this language.
2. `work/speaker_map.md` — who speaks each radio/dialogue code and their gender.
3. `work/profile.json` — this language's mechanical rules (question mark, capitals, forbidden transliterations).
4. `work/chunks/<chunk>.json` — your chunk. Each entry has:
   - `i`: integer id, `msgid`: English source, `main`: category, `speaker` / `speaker_name`: who speaks,
   - `refs`: source file/JSON path(s) — context hints (`radio_lines_prologue` = tutorial, etc.),
   - `comment`: extra POT notes such as "Part of a longer text: joined to other words in the game." or
     "The [word] at the start picks the face: leave it in English."

## Workflow

1. Read your chunk file. Translate **every entry** in it.
2. Write `work/maps/<chunk>.json`: a flat JSON object mapping the index **as a string** to the translation,
   e.g. `{"123": "...", "456": "..."}`. UTF-8, `ensure_ascii=False`. Every chunk index exactly once; no others.
   Using a short Python script to assemble it from an `{index: translation}` mapping avoids msgid copying errors.
3. Run from the repository root:

       python tools/ndiv_loc.py --root translations/ndiv_translation_<lang> import-map <chunk>
   It checks placeholders, newlines, leading/trailing whitespace, face tags, replacement characters and the
   language rules in `work/profile.json`, then writes `work/translations/tr_<chunk>.json` when clean. Fix the
   map and rerun until it prints `OK`.
4. Report back: entry count, `OK` status, entries you were unsure about, and entries that should stay in
   English. For an entry that is plainly machine text, debug output, an internal key or a fixed name, write
   the **English source unchanged** as its map value and flag it in the report. Never leave a map value empty;
   `import-map` rejects empty strings.

## Structural rules (enforced)

- Keep the **order and exact spelling** of every placeholder: `%s`, `%d`, `%02d`, `%.1f`, `%+.1f`, `%%`,
  `{name}`, `{mission}`, `[happy]`, `[E]`, `[%s]`, `<...>`. Same count, same order. Rephrase around them
  rather than swapping two placeholders. If a placeholder is an English grammar word (`{their}`, `{her}`,
  `{them}`, `{HAS}`, `{s}`? check the chunk), prefer a natural sentence that drops it over leaving English
  words in the sentence, and tell the coordinator which strings dropped a placeholder.
- Keep the **same number of real newlines** (`\n`). Preserve leading/trailing spaces exactly, including runs
  of spaces used for aligned HUD/console text. If the source has a literal backslash-n (`\\n` in JSON), keep
  it literal.
- Keep leading face tags such as `[sad]`, `[serious]`, `[happy]`, `[shy]`, `[neutral]` in English at the very
  start. They control portrait/expression lookup.
- Keep Japanese characters and decorative Japanese text wherever the source has them; translate only the
  English part. For `Japanese\nEnglish` subtitle pairs keep the Japanese line and put the translation on the
  English line. If a source entry is only a name, key, code or Japanese line, it may remain identical.
- Punctuation: follow `work/profile.json`. If it says `forbid_ascii_question`, write questions with the
  language's question mark (e.g. Greek `;`, Chinese/Japanese `？`) and never ASCII `?` in text you write. Use
  the language's normal quotation marks, dashes and decimal separators; keep the source's symbols inside
  formats/placeholders.
- **ALL-CAPS source strings:** render UI labels in the target language's all-caps style. If the profile lists
  `accented_uppercase_chars` (e.g. Greek), ALL-CAPS labels must not contain accented capitals; keep
  diaeresis where the language requires it. Mixed-case sentences keep normal accents.
- Preserve `%` literal signs, numbers, units and key names. Key legends (`LMB`, `RMB`, `Esc`, `Enter`, `Space`,
  `F1`–`F12`, `PAGE UP`, `NUMPAD +`), acronyms and model codes stay as they appear in the source unless the
  glossary explicitly translates them.

## Names and terminology

- **Default names rule (change only if `work/glossary.md` says otherwise):** all proper names stay in Latin
  exactly as in the English source — people (`Yuma Kirishima`, `Kagari`, `Tsukikage`, `Hayabusa`, `Kurenai`,
  `Shirasagi`, `Kogarashi`, `Ibuki`, `Shigure`, `Yashiro`, `Tachibana`, `Morishita`, `Ogata`, `Kurosawa`,
  `Iwasaki`, `Fujimura`, `Asakura`, `Kuze`, `Oba`, `Arima`), places (`Kitayama`, `Kashgar`, `Kamiyama`,
  `Osaka`, `Kyoto`, ...), units (`TAKA`, `HOTARU`, `SHIDEN`, `Thunderbolts`, `FIREFLIES`), operations
  (`LASERJAGD`, `THE SEAWALL`, `REFUGEE EXTRACTION`, `SEARCH AND DESTROY`, `BEACHHEAD`, `THREE GROUPS`,
  `THE MINAMIDA LINE`), bases (`Hall of Heroes`), models (`Type-77 Gekishin`, `Type-94 Shiranui`, `F-4J`,
  `F-15J`, `A-10`, `Type-79`, `Type-87`, `Type-92`) and brands (`PEEPMASTER`, `COFEFE`, `Croaka-Cola`,
  `BETA-BASH`). Ranks, titles and descriptive words are translated: e.g. English `Captain Kurenai's wing`
  becomes `<rank> Kurenai's wing` with the rank and "wing" in the target language.
- Country names use the normal target-language form (e.g. Greek `Ιαπωνία`, `Γερμανία`).
- Fixed terms from `work/glossary.md`: follow it for sortie/mission/operation/wing/flight/wingman, BETA,
  TSF, BETA class names, NOE/HAF/RTB/FARP, ranks, units, UI labels and recurring verbs.
- **Universe terms stay in English, uninflected:** BETA names without `-class` (`Laser`, `Grapplers`), `Hive`,
  `jump unit`, `Tactical Surface Fighter` and callsigns, including pilots and ships called by number (`Three`).
  See `work/glossary.md` section 4.
- Do not translate acronyms, callsigns, model designations, operation names, brands, `BETA`, `TSF`, `NOE`,
  `HAF`, `RTB`, `FARP`, `CP`, `OK`, `FPS`, `HUD`, `AI`, `TSF OS`, `PEEPMASTER`, `COFEFE`, `Croaka-Cola`,
  `BETA-BASH` unless the glossary says so.

## Voice and grammar

- Use `speaker_name` and `work/speaker_map.md` for who is speaking. Character gender matters wherever the
  target language marks gender on verbs, adjectives, participles or pronouns. The player character in the
  **story** is Yuma (male, cadet, callsign `Hotaru-4`). In playtesting and multiplayer, do not assign a
  gender to the player's pilot: rewrite to avoid gendered agreement about the player. For uncertain speakers
  (generic radio voice, `ME`, crowds), use gender-neutral constructions.
- Voices: Kagari calm and decisive; Tsukikage quiet, a little fatalistic; Hayabusa mouthy, nervy, loud;
  Kurenai stern with dry humour; Shirasagi formal and politely merciless; Kogarashi loud and cheerful about
  machines; Ibuki warm and always hungry; Shigure shy, brilliant, apologetic; Hotaru cadets are rookies under
  fire. Keep the military tone direct, concise and cinematic. Don't sanitise swearing; make it sound like
  something a pilot would actually say in the target language.
- Translate meaning, not word-for-word. Natural target-language phrasing beats a literal calque. Short
  HUD/UI labels must be short and clear; long settings descriptions stay complete and readable.
- Radio lines are spoken aloud at speed: keep them speakable and keep repeated template lines consistent
  within your chunk.
- Build the sentence around placeholders so the substituted value stays in a grammatical form that works
  for any value (often the nominative, or an indeclinable/Latin name). Avoid adding articles or gendered
  adjectives that depend on the placeholder's unknown gender.
- Card game (`BETA-BASH`): card and attack names are short, punchy and funny; adapt puns into the target
  language where possible. Keep rules text precise. Lore/archive: formal encyclopedic prose, third person,
  consistent terminology, preserve paragraph breaks (`\n\n`).
- Naming brands, shop items and onomatopoeia may be adapted for naturalness; keep proper names as above.

## Common pitfalls

- A missing, duplicated or reordered placeholder; a `%s` moved just to fix word order.
- A dropped/added newline, leading/trailing space or Japanese character.
- Translating a name, callsign, unit, operation or model that the glossary says stays Latin.
- Translating an internal lookup key or debug string instead of leaving the English unchanged and flagging it.
- Non-ASCII question marks, accents in ALL-CAPS labels, or the wrong quotation marks for the language.
- Forgetting that a shared English string is translated once (POT msgids are unique, no msgctxt): choose a
  wording that works in every context listed in `refs`.
- Only write your own `work/maps/<chunk>.json` (and the importer's output `work/translations/tr_<chunk>.json`).

## Indonesian (id) notes (binding)

- Write Modern Standard Indonesian (*Bahasa Indonesia*) in standard EYD/PUEBI spelling. ASCII `?` and `!` are normal; use normal Indonesian punctuation (`"..."`, `...`). English ALL-CAPS labels become natural ALL-CAPS Indonesian labels (`PENGATURAN`, `MISI SELESAI`, `SORTI`); Latin acronyms stay as in the source (`BETA`, `TSF`, `NOE`, `HUD`, `AI`).
- Indonesian has no grammatical gender, no plural inflection on nouns/verbs and no case endings: never add gendered words or agreement, and never gender the playtesting/multiplayer player. Story Yuma is male but needs no gender marking. In UI address the player as `Anda`; peers in dialogue use `kau`/`kamu`; superiors use rank or `Anda`. Ranks precede names (`Kapten Kurenai`, `Letnan Yashiro`).
- Follow `work/glossary.md` exactly for ranks, `sortie` → `sorti`, `mission` → `misi`, `operation` → `operasi`, `wing` → `sayap`, `flight` → `penerbangan`, `wingman` → `wingman`/`pengiring`, `flight lead` → `pemimpin penerbangan`, and all proper names in Latin (never respell names/callsigns/places).
- Universe terms stay in English without `-class`: `Laser`, `Heavy Laser`, `Soldier`, `Warrior`, `Tank`, `Grappler`, `Destroyer`, `Fort`, `Reactor`; `Hive`, `jump unit`, `Tactical Surface Fighter`/`TSF` and callsigns (including pilots/ships called by number, `Three`) also stay in English. Ordinary tanks, lasers, soldiers and fire are translated normally. `AI` stays `AI`.
- Keep `pintle` = `tumpuan bahu` (HUD `TUMPUAN`) distinct from `pylon` = `pilon`. Translate `Eight Minutes of Death` as `Delapan Menit Kematian`, keeping `GIDS`.
- English grammar placeholders (`{her}`, `{them}`, `{their}`, `{THEM}`, `{THEY}`, `{HAS}`, `{s}`, `{theyre}`) must be rewritten out in natural Indonesian. English plural/verb suffix `%s` (e.g. `sortie%s`, `%d%s`) cannot attach to Indonesian; keep the Indonesian noun plus `%s` if needed and flag the index. Do NOT drop real placeholders (`{name}`, `{n}`, `{who}`, `%s`, `%d`, ...), newlines, leading/trailing spaces, face tags or markup.
- New 0.8.0 content includes custom mission builder / operation editor UI. Translate player-facing menu labels, tooltips and descriptions using the glossary terms; keep pure debug/diagnostic overlay text, lookup keys, internal identifiers and code strings in English unchanged and flag them in your report.
- Keep any Japanese characters already present in the source (decorative/bilingual labels and subtitles); translate only the English part and preserve newlines exactly.
- Write the full map file `work/maps/<chunk>.json` with every entry, then run `.\.venv\Scripts\python tools/ndiv_loc.py import-map <chunk>` and fix until `OK`. 5-10 minutes of focused work per chunk is normal; do not stop early or leave entries out.
