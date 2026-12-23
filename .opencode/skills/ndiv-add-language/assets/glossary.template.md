# Glossary and style guide — {{LANGUAGE}} ({{LANG}})

Status: **draft — agree this with the requester before bulk translation.** Everything here is binding for
translators once approved. Keep the filled glossary in this file; translators read it, and the coordinator's
`consistency` check uses the matching regex rules in `work/config.json`.

## 1. Language and style

- **Language/script:** {{LANGUAGE}}. Choose the variety, spelling standard and script policy with the requester.
- **Register:** default to the tone of the English: direct, military, cinematic. Decide how formal officers
  are, how winged peers address each other, and how much slang/swearing is natural in the target language.
- **UI voice:** short labels are nominal; instructions are concise imperatives. Use a consistent person
  (singular or polite plural) for UI hints and settings descriptions.
- **Gender:** list every recurring speaker and the player in `work/speaker_map.md`. Mark which characters
  are female/male and how the target language expresses that in verbs, adjectives, pronouns and titles.
  In playtesting/multiplayer the player's pilot has no fixed gender: avoid agreeing gendered words with the
  player. For uncertain speakers use neutral constructions.
- **Capitals and punctuation:** decide the rules for ALL-CAPS labels, question marks, quotation marks,
  dashes, ellipses and decimal/thousands separators. Put mechanical checks in `work/profile.json`.
- **Numbers and units:** keep numeric placeholders/format specifiers; keep HUD unit symbols short; write
  units in running prose the way the language normally does.
- **Structure:** preserve newline counts, leading/trailing spaces, face tags (`[sad]` etc.), placeholders and
  decorative Japanese. Rewrite around placeholders instead of reordering or declining them.
- **Japanese:** keep decorative Japanese titles and the Japanese line of bilingual subtitles; translate the
  English component only.

## 2. Proper names and callsigns

**Default decision — names stay exactly as in the English source (Latin script).**

| English | In translation | Notes |
|---|---|---|
| Yuma Kirishima | Yuma Kirishima | story protagonist, female, HOTARU-4 |
| Kagari, Tsukikage, Hayabusa, Kurenai, Shirasagi, Kogarashi, Ibuki, Shigure, Yashiro | unchanged | characters |
| Tachibana, Morishita, Ogata, Kurosawa, Iwasaki, Fujimura, Asakura, Kuze, Oba, Arima | unchanged | characters |
| Kitayama, Kashgar, Kamiyama, Osaka, Kyoto, ... | unchanged | places and bases; translate descriptive words around them: e.g. `Forward Base Kitayama` |
| TAKA, HOTARU, SHIDEN, Thunderbolts, FIREFLIES, Hall of Heroes | unchanged | units, nicknames, named places |
| LASERJAGD, THE SEAWALL, REFUGEE EXTRACTION, SEARCH AND DESTROY, BEACHHEAD, THREE GROUPS, THE MINAMIDA LINE | unchanged | operation names |
| Type-77 Gekishin, Type-94 Shiranui, F-4J, F-15J, A-10, Type-79, Type-87, Type-92 | unchanged | model/weapon designations |
| PEEPMASTER, COFEFE, Croaka-Cola, BETA-BASH | unchanged | brands and game titles |
| Countries (Japan, Germany, ...) | normal target-language form | e.g. Greek Ιαπωνία, Γερμανία |

- Translate ranks, titles and descriptive words; keep Latin names unchanged and uninflected. If a title
  normally precedes a name in the target language, put the translated title there.
- If the requester prefers names localised, say so in this section, update `names` in `work/config.json`
  (set it to `[]` if names should be transliterated) and update `work/profile.json`'s `transliteration_traps`.
- Record any name you had to inflect/adapt around (e.g. dropping an article) as a note for QA.

## 3. Ranks and forms of address

Fill this table from the POT and the English source. Starter:

| English | Translation | Abbreviation / address form |
|---|---|---|
| Cadet | | |
| 2nd Lt. / Second Lieutenant | | |
| 1st Lt. / First Lieutenant | | |
| Capt. / Captain | | |
| Maj. / Major | | |
| Lt. Col. / Lieutenant Colonel | | |
| Col. / Colonel | | |
| Maj. Gen. / Major General | | |
| Corporal | | |

Decide how subordinates address female/male superiors and how superiors address cadets. Record it here.

## 4. Core terminology

Fill this table before bulk translation. Keep it in sync with the `terms` / `keep_latin` rules in
`work/config.json`.

### Game and UI

| English | Translation | Notes |
|---|---|---|
| Never Die in Vain | unchanged | title |
| settings | | |
| single player / multiplayer | | |
| playtesting | | |
| developer menu | | |
| mods | | |
| credits | | |
| sortie | | choose one word for `SORTIE` and derivatives |
| mission | | distinguish from sortie/operation |
| operation | | |
| mission board | | |
| briefing / debrief | | |
| wing | | formation/group |
| flight | | e.g. `Taka Flight` |
| wingman / wingmate | | |
| flight lead | | |
| lobby / hangar / loadout | | |
| TSF model | | |
| pilot / cadet | | |
| simulator | | |
| mission complete | | |
| signal lost / machine down | | |
| objective / kills | | |
| killed in action | | |
| causality glitch | | setting name |

### TSF, BETA and combat

| English | Translation | Notes |
|---|---|---|
| Tactical Surface Fighter (TSF) | unchanged | keep `TSF`; full term only where the source spells it out |
| BETA | BETA | keep; decide article/gender/number in prose |
| Soldier-class | Soldier |  |
| Warrior-class | Warrior |  |
| Tank-class | Tank |  |
| Grappler-class | Grappler |  |
| Destroyer-class | Destroyer |  |
| Laser-class | Laser | short HUD form `LASER` |
| Heavy Laser-class | Heavy Laser |  |
| Fort-class | Fort |  |
| caste / herd / horde / swarm / wave | | |
| Hive | unchanged | |
| jump unit | unchanged | |
| jump mode | | |
| NOE / HAF / RTB / FARP | NOE / HAF / RTB / FARP | keep the acronyms |
| chaff / propellant / heat | | chaff = countermeasure; not the same as "flare" |
| safety / arms | | |
| terrain assist / formation lock / aim assist | | |
| soft lock / dash | | |
| assault cannon / 120 mm cannon | | |
| shoulder pintles | | decide a short HUD form and a prose form |
| supply pod / resupply | | |
| forward base / firebase / evacuation / convoy | | decide road convoy vs naval convoy wording |
| hardsuit / cockpit / sensor | | |
| TSF OS / PEEPMASTER / COFEFE / Croaka-Cola / BETA-BASH | unchanged | brands and titles |
| Eight Minutes of Death / GIDS | | translate term, keep acronym `GIDS` |

### Universe terms stay in English

**Default decision: BETA class names, `Hive`, `jump unit`, `Tactical Surface Fighter` and callsigns stay in
English, uninflected.** Literal translations read badly to players. Change this only if the requester asks for it, for
example where the language has established Muv-Luv terms (Japanese, Chinese).

- **Drop the `-class` postfix:** `Laser-class` is `Laser`, or `Lasers` when the source means several; `LASER-CLASS` is
  `LASER`. Otherwise keep the source's form, number and capitals: `Grapplers`, `jump units`.
- This includes a bare name that means the BETA (`a Destroyer`, `Grapplers`). Ordinary tanks, fuel tanks,
  human soldiers, laser beams, laser warnings and the laser ceiling are translated.
- Short labels that can mean either (`TANK`, `TANKS`, `LASER`, `LASERS`, `SOLDIER`) stay in English.
- **Number callsigns:** a pilot or ship called by number stays in English (`Cut the chatter, Three.`). So
  does Kurenai's `fireflies`. Counts (`two minutes`) and numbered places, boats and units (`Hangar Four`,
  `Battery Two`) are translated.
- **Word order:** these names have no case endings. In a language that marks case, order the sentence so it
  is clear who did what (`Four got run down by a Destroyer`).

### Places, units, operations (keep Latin unless requester decides otherwise)

List the names that occur in your chunks; do not translate them. Record tricky generic words around names:
`Προκεχωρημένη Βάση Kitayama` (Greek example), `Πτήση HOTARU`, `Η πτέρυγα της Λοχαγού Kurenai`.

## 5. Special cases

- **Internal keys / debug / machine text:** if an entry is plainly a lookup key, code identifier or debug
  overlay, keep the English source unchanged and flag it in the chunk report; the coordinator adds it to a
  skip list. Do not translate it.
- **Acronym-only strings:** leave identical or empty (the game falls back to English). Add them to
  `skip_name_ids` if the validator should treat them as non-player.
- **Placeholders that are English grammar words** (`{their}`, `{her}`, `{them}`, `{HAS}`, `{THEY}`, `{s}`):
  rewrite the sentence naturally without them. Never leave an English pronoun/verb placeholder in a target-language sentence.
- **English plural suffix `%s`** (e.g. `%d sortie%s`): a target-language suffix cannot be appended to an
  English stem. Either choose a construction that works for both numbers, or keep the Latin word plus `%s`
  and flag it for a possible code-side fix. Record what you did.
- **Shared English strings:** POT msgids are unique and have no `msgctxt`. Pick a translation that works in
  every context listed in `refs`; if two contexts conflict, note it for the coordinator.
- **Puns in card names:** follow section 2 for proper names; adapt card-name puns creatively if the glossary
  allows it.
- **Versioned files:** the active game file follows the requester's naming,
  `<lang>_v<version>.po` in `<game>/user-dropbox/` (e.g. `zh_CN_v1.0.0.po`). Never rename an existing `.po`
  to `<lang>.po`; optional archive copies go to `releases/<lang>_v<version>.po` only.
