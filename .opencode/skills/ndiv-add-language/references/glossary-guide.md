# Writing `work/glossary.md` for a new language

`work/glossary.md`, `work/TRANSLATOR_BRIEF.md`, `work/speaker_map.md` and
`work/profile.json` are pasted verbatim into the model's system prompt on every batch
(`runner/prompt.py`). The model treats them as binding, so the glossary is the main lever
on translation quality. The scaffold starts from the repository template with a
`Status: **draft …**` banner; replace the draft with the agreed decisions before the
first real translation.

## What to agree with the requester first

These choices change hundreds of strings and are hard to fix after the fact:

1. **Script and variety** — spelling standard (e.g. Classical vs Ecclesiastical Latin,
   macrons or none; Brazilian vs European Portuguese), formal vs informal register.
2. **Names policy** — default: proper names, callsigns, units, operations, models and
   brands stay in Latin exactly as in the English source; ranks, titles and descriptive
   words are translated; countries use the normal target-language form. Universe terms
   (BETA class names, Hive, jump unit, Tactical Surface Fighter, callsigns including pilots
   called by number) also stay in English, and BETA names drop the `-class` postfix (`Laser`).
   Translate them only with a native speaker's word list, as Russian does. If names should
   be localised, say so in the glossary and mirror it in `config.json` (`names`,
   `transliteration_traps`).
3. **Word for recurring core terms** — sortie, mission, operation, wing, flight, wingman,
   pilot, cadet, aim assist, convoy (road vs naval), etc. One form per concept; list accepted variants if any.
4. **Punctuation and capitals** — question mark, quotation marks, dashes, ellipsis, how
   ALL-CAPS labels are rendered. Mirror mechanical rules in `work/profile.json`.
5. **Voices and gender** — characters are listed in `work/speaker_map.md` (shared across
   languages); in the glossary state how gender/agreement is handled for the story
   player character (Yuma, female) versus the genderless playtesting/multiplayer pilot,
   and for unknown speakers.

## How to fill the template

Keep the template's numbered sections; they map to the POT categories and make review easy.

- **Section 1 — Language and style:** variety, register, UI voice, gender/agreement
  strategy, capitals/punctuation, numbers and units, structure rules (newlines,
  whitespace, placeholders, face tags, decorative Japanese stays untouched), names rule.
- **Section 2 — Proper names and callsigns:** keep the default table unless the
  requester decides otherwise; add any name you had to adapt around.
- **Section 3 — Ranks and forms of address:** fill the table completely (Cadet through
  Maj. Gen., Corporal). Decide how subordinates address superiors and vice versa.
- **Section 4 — Core terminology:** fill every row of "Game and UI" and "TSF, BETA and
  combat" with the chosen translation (or `unchanged` for brands/titles). Add places,
  units and operations only to flag tricky generic words around names. Keep this table
  and `config.json` in sync.
- **Section 5 — Special cases:** keep the generic guidance (internal keys stay English
  and are flagged; acronym-only strings; English grammar placeholders; English plural
  `%s`; shared msgids; puns; versioned files). Add language-specific cases here.

## Keeping glossary and `config.json` in sync

- Each row in the core terminology tables that has a stable, distinctive regex becomes a
  `terms` entry in `config.json`: `source` matches the English, `target` is a regex
  matching the accepted translation(s), with the Latin/English fallback where the model
  may legitimately keep it (e.g. `"target": "出撃|sortie"`). `consistency` reports misses;
  the prompt lists every rule. Avoid rules for very common words where the translation
  legitimately varies.
- Acronyms, brands and universe terms listed in the `keep_latin` table are already in the scaffold's
  `keep_latin` list; add any extra ones the language needs.
- If you add `profile.json` rules (question mark, target script, transliteration traps),
  repeat the human-readable rule in the glossary so the model sees both.

## Quality bar

The translator brief already tells the model to translate meaning, not words, and to
keep HUD labels short. Good glossaries are concise and decisive: one preferred form per
term, short notes only where a form is ambiguous. Write rules, not essays — the whole
file is sent on every request. After the first `limit` smoke run, read a sample of the
draft PR's `dist/*.po` and tighten any term the model got wrong by adding it to the
glossary and `terms`.
