# Glossary and style guide — Latin (la)

Status: **approved for the first translation pass.** These decisions are binding for translators. Keep
the glossary and the matching regex rules in `work/config.json` in sync; `consistency` checks the
rules against the catalogue.

## 1. Language and style

- **Language/script:** Classical Latin, written without macrons (plain `a e i o u y`, no diacritics).
  Use Latin script and standard Latin spelling.
- **Register:** direct, military, concise, cinematic. Officers and NCOs speak in a formal but plain
  military register; peers and cadets use direct address (`tu`, plural `vos` for a flight or group).
  Avoid modern slang calques and English word order; write natural Latin sentences.
- **UI voice:** short labels are nominal (one noun or noun phrase, upper case in ALL-CAPS slots);
  instructions are concise imperatives (`Selige...`, `Aperi...`). Keep labels short enough for the
  HUD and menus. Address the player as `tu` (singular) or `vos` (plural flight/group).
- **Gender:** Latin marks gender on adjectives, participles and pronouns, so use `work/speaker_map.md`
  for named characters (Yuma is male; the other women in the speaker map are female; Kuze, Arima, Oba, Ogata, Iwasaki and
  Fujimura are male; generic radio voices are neutral). Address the player in the second person
  (`tu`/`vos`, where verb endings do not mark gender) and avoid participles/adjectives that must agree
  with the player's unknown gender. When gender is unknown or neutral, use neuter or impersonal
  constructions rather than guessing.
- **Capitals and punctuation:** questions use ASCII `?`; do not use the Greek `;` or full-width `？`.
  Use standard Latin punctuation: comma, colon, semicolon, period, parentheses, and `...` for ellipsis.
  Avoid decorative dashes and smart quotes in short UI labels. ALL-CAPS source labels become ALL-CAPS
  Latin labels; mixed-case sentences use normal sentence case. Keep the source's symbols inside
  formats and placeholders.
- **Numbers and units:** keep numeric placeholders and format specifiers unchanged. Keep short HUD
  unit symbols (`km`, `m`, `mm`, `s`, `%`) as in the source; write units normally in prose.
- **Structure:** preserve exact placeholder order and spelling, newline counts, leading/trailing spaces,
  face tags (`[sad]`, `[happy]`, ...) and decorative Japanese. Rewrite around placeholders instead of
  moving or declining them.
- **Japanese:** keep decorative Japanese titles and the Japanese line of bilingual subtitles; translate
  only the English component.

## 2. Proper names and callsigns

**Decision: proper names, callsigns, units, operations, models and brands stay in Latin exactly as in
the English source and are not declined.**

| English | In translation | Notes |
|---|---|---|
| Yuma Kirishima | Yuma Kirishima | protagonist, male, HOTARU-4 |
| Kagari, Tsukikage, Hayabusa, Kurenai, Shirasagi, Kogarashi, Ibuki, Shigure, Yashiro | unchanged | characters |
| Tachibana, Morishita, Ogata, Kurosawa, Iwasaki, Fujimura, Asakura, Kuze, Oba, Arima | unchanged | characters |
| Kitayama, Kashgar, Kamiyama, Osaka, Kyoto, ... | unchanged | places and bases; translate descriptive words around them, e.g. `Basis anterior Kitayama` |
| TAKA, HOTARU, SHIDEN, Thunderbolts, FIREFLIES, Hall of Heroes | unchanged | units, nicknames, named places |
| LASERJAGD, THE SEAWALL, REFUGEE EXTRACTION, SEARCH AND DESTROY, BEACHHEAD, THREE GROUPS, THE MINAMIDA LINE | unchanged | operation names |
| Type-77 Gekishin, Type-94 Shiranui, F-4J, F-15J, A-10, Type-79, Type-87, Type-92 | unchanged | model/weapon designations |
| PEEPMASTER, COFEFE, Croaka-Cola, BETA-BASH | unchanged | brands and game titles |
| Countries (Japan, Germany, ...) | normal Latin form, e.g. `Iaponia`, `Germania` | countries are translated |

- Translate ranks, titles and descriptive words; keep names unchanged and uninflected. Where a title
  normally precedes a name, put the translated title before it (e.g. `Centurio Kurenai`).
- Never add Latin case endings to a proper name. If a sentence needs a case, use a preposition
  (`cum Kurenai`, `ad Kitayama`, `a Kurenai`) or restructure so the name stays uninflected.
- Record any name you had to work around in the chunk report.

## 3. Ranks and forms of address

| English | Translation | Abbreviation / address form |
|---|---|---|
| Cadet | Tiro | Tir. — address a cadet as `Tiro` or by name |
| 2nd Lt. / Second Lieutenant | Optio | Opt. |
| 1st Lt. / First Lieutenant | Optio Prior | Opt. Pr. |
| Capt. / Captain | Centurio | Cent. — address as `Centurio` |
| Maj. / Major | Tribunus | Trib. — address as `Tribune` |
| Lt. Col. / Lieutenant Colonel | Tribunus Locumtenens | Trib. Loc. |
| Col. / Colonel | Tribunus Militum | Trib. Mil. — address as `Tribune` |
| Maj. Gen. / Major General | Legatus Militaris | Leg. Mil. — address as `Legate` |
| Corporal | Decurio | Dec. |

- Subordinates address superiors by rank and name or by rank alone (`Centurio`, `Tribune`, `Legate`);
  superiors address cadets as `Tiro` or by surname. Peers use names or callsigns.
- Keep rank abbreviations in narrow HUD slots; do not decline rank titles when they stand before a name.

## 4. Core terminology

Keep these forms consistent. Case endings may change to fit the sentence (e.g. `excusio` /
`excusione` / `excusiones`); use the stem shown in the Notes where a term check exists.

### Game and UI

| English | Translation | Notes |
|---|---|---|
| Never Die in Vain | unchanged | title |
| settings | Optiones | UI |
| single player / multiplayer | Lusor unus / Lusores plures | separate labels |
| playtesting | Probatio lusoria | |
| developer menu | Index editoris | |
| mods | Additamenta | |
| credits | Gratiae | |
| sortie | Excursio | verb `excurrere`; HUD `EXCURSIO` |
| mission | Missio | distinguish from sortie and operation |
| operation | Operatio | |
| mission board | Tabula missionum | |
| briefing / debrief | Praelocutio / Postlocutio | |
| wing | Ala | formation/group |
| flight | Turma | e.g. `Turma TAKA`; name unchanged |
| wingman / wingmate | Conturmalis | |
| flight lead | Dux turmae | |
| lobby / hangar / loadout | Vestibulum / Hangar / Sarcina | |
| TSF model | Typus TSF | |
| pilot / cadet | Aviator / Tiro | |
| simulator | Simulator | |
| mission complete | Missio perfecta | |
| signal lost / machine down | Signum amissum / Machina diruta | |
| objective / kills | Propositum / Interfecti | |
| killed in action | In pugna cecidit | gender-neutral verb |
| causality glitch | Vitium causalitatis | setting name |

### TSF, BETA and combat

| English | Translation | Notes |
|---|---|---|
| Tactical Surface Fighter (TSF) | Pugnator Superficiei Tacticus (TSF) | keep `TSF`; give the full term only where the source spells it out |
| BETA | BETA | unchanged; treat as indeclinable neuter plural and avoid gender agreement |
| Soldier-class | Classis Militis | |
| Warrior-class | Classis Bellatoris | |
| Tank-class | Classis Carri | |
| Grappler-class | Classis Comprehensoris | |
| Destroyer-class | Classis Destructoris | |
| Laser-class | Classis Laseris | short HUD form `LASER` |
| Heavy Laser-class | Classis Laseris Gravis | |
| Fort-class | Classis Castelli | |
| caste / herd / horde / swarm / wave | Casta / Grex / Multitudo / Examen / Unda | |
| Hive | Alveus | |
| jump unit / jump mode | Unitas saltus / Modus saltus | |
| NOE / HAF / RTB / FARP | NOE / HAF / RTB / FARP | keep the acronyms |
| chaff / propellant / heat | Furfur / Propulsorium / Calor | chaff = countermeasure, not flare |
| safety / arms | Tutela / Arma | safety = weapon safety |
| terrain assist / formation lock / aim assist | Auxilium terrae / Clausura formationis / Auxilium scopi | |
| soft lock / dash | Clausura mollis / Impetus | |
| assault cannon / 120 mm cannon | Tormentum oppugnatorium / Tormentum 120 mm | |
| shoulder pintles | Paxilli umerales | short HUD form may be `PAXILLI` |
| supply pod / resupply | Capsula copiarum / Nova copia | |
| forward base / firebase / evacuation / convoy | Basis anterior / Basis tormentorum / Evacuatio / Commeatus (land), Classis oneraria (naval) | choose convoy wording by context |
| hardsuit / cockpit / sensor | Exuviae durae / Gubernaculum / Sensorium | |
| TSF OS / PEEPMASTER / COFEFE / Croaka-Cola / BETA-BASH | unchanged | brands and titles |
| Eight Minutes of Death / GIDS | Octo minuta mortis / GIDS | translate the term, keep `GIDS` |

### Places, units, operations

Keep the Latin names unchanged and uninflected; translate only the generic words around them, e.g.
`Basis anterior Kitayama`, `Turma HOTARU`, `Ala Kurenai`. Operation names stay exactly as in the
source.

## 5. Special cases

- **Internal keys / debug / machine text:** if an entry is plainly a lookup key, code identifier or
  debug overlay, keep the English source unchanged and flag it in the chunk report. Do not translate it.
- **Acronym-only strings:** leave identical or empty (the game falls back to English). Add them to
  `skip_name_ids` only if the validator should treat them as non-player.
- **Placeholders that are English grammar words** (`{their}`, `{her}`, `{them}`, `{HAS}`, `{THEY}`,
  `{s}`): rewrite the sentence naturally without them and report the index for `placeholder_exceptions`.
  Never leave an English pronoun or verb placeholder in a Latin sentence.
- **English plural suffix `%s`** (e.g. `%d sortie%s`): a Latin suffix cannot be appended to an English
  stem; choose a construction that works for both numbers, or keep the Latin word plus `%s` and flag it
  for a possible code-side fix.
- **Shared English strings:** POT msgids are unique and have no `msgctxt`. Pick a translation that works
  in every context listed in `refs`; if two contexts conflict, note it for the coordinator.
- **Puns in card names:** follow section 2 for proper names; adapt card-name puns creatively in Latin
  where the glossary allows it.
- **Versioned files:** the active game file follows `<install_filename>` in `work/config.json`
  (`Latina_<version>.po`). Never rename an existing `.po`; optional archive copies go to
  `releases/<lang>_<version>.po` only.
