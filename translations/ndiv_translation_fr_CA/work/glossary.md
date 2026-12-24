# Glossary and style guide — Canadian French (fr_CA)

Status: **ready for the first translation pass.** These decisions are binding for translators. Keep the glossary and the
matching regex rules in `work/config.json` in sync; `consistency` checks the rules against the catalogue.

## 1. Language and style

- **Language/script:** Quebec/Canadian French, standard written spelling with all accents and `œ`/`æ`, OQLF vocabulary. French for
  France is a separate workspace (`fr`): do not use its slang, ranks or punctuation here.
- **Register:** direct, military, cinematic. Narration, UI and officers use standard Quebec French, not joual. Peers and cadets may
  sound colloquial (`correct`, `pas pire`, `t’es où?`, `on y va`), without phonetic spelling. Use `tu` among peers, cadets and
  family, and from officers to cadets; `vous` toward superiors and in formal radio traffic. Where the English swears hard, use
  Quebec `sacres` (`câlisse`, `tabarnak`, `crisse`) sparingly; for mild swearing use `maudit`, `merde`. Never `putain`.
- **UI voice:** short labels are nominal (`Paramètres`, `Hangar`); instructions address the player as `vous` with concise
  imperatives (`Sélectionnez...`, `Appuyez sur R`, `Maintenez...`).
- **Vocabulary:** prefer `clavarder`/`clavardage` (chat), `courriel`, `fin de semaine`, `stationnement`, `breffage`; avoid France-only
  words (`week-end`, `mec`, `meuf`, `bosser`, `bagnole`) and English loans where a Quebec term is current.
- **Gender:** named characters follow `work/speaker_map.md`; Yuma is female in the story. In playtesting and multiplayer the
  player's pilot has no fixed gender: rephrase around agreeing adjectives and participles (`Machine perdue`, `À vous de jouer`).
  Do not use inclusive midpoints (`prêt·e`).
- **Capitals and punctuation:** Canadian spacing: **no** space before `;`, `?` and `!`; a no-break space (U+00A0) before `:` and
  inside « ... ». Do not add one inside placeholders, times, key names or code. Never use U+202F: the game font may not have it.
  Use `’` as apostrophe, `—` for dialogue breaks. Keep accents on capitals (`ÉVACUATION`). Sentence case unless the source is ALL-CAPS.
- **Numbers and units:** keep numeric placeholders and format specifiers unchanged. Use a decimal comma in running prose, but keep
  numbers in HUD readouts, code and formats as in the source. Keep HUD unit symbols short.
- **Structure:** preserve exact placeholder order and spelling, newline counts, leading/trailing spaces, face tags (`[sad]`,
  `[happy]`, ...) and decorative Japanese. Rewrite around placeholders instead of moving or declining them.
- **Japanese:** keep decorative Japanese titles and the Japanese line of bilingual subtitles; translate only the English component.

## 2. Proper names and callsigns

**Decision: proper names, callsigns, units, operations, models and brands stay in Latin script exactly as in the English source.**

| English | In translation | Notes |
|---|---|---|
| Yuma Kirishima | Yuma Kirishima | story protagonist, female, HOTARU-4 |
| Kagari, Tsukikage, Hayabusa, Kurenai, Shirasagi, Kogarashi, Ibuki, Shigure, Yashiro | unchanged | characters |
| Tachibana, Morishita, Ogata, Kurosawa, Iwasaki, Fujimura, Asakura, Kuze, Oba, Arima | unchanged | characters |
| Kitayama, Kashgar, Kamiyama, Osaka, Kyoto, ... | unchanged | places and bases; translate descriptive words around them, e.g. `Base avancée Kitayama` |
| TAKA, HOTARU, SHIDEN, Thunderbolts, FIREFLIES, Hall of Heroes | unchanged | units, nicknames, named places |
| LASERJAGD, THE SEAWALL, REFUGEE EXTRACTION, SEARCH AND DESTROY, BEACHHEAD, THREE GROUPS, THE MINAMIDA LINE | unchanged | operation names |
| Type-77 Gekishin, Type-94 Shiranui, F-4J, F-15J, A-10, Type-79, Type-87, Type-92 | unchanged | model/weapon designations |
| PEEPMASTER, COFEFE, Croaka-Cola, BETA-BASH | unchanged | brands and game titles |
| Countries (Japan, Germany, ...) | normal Canadian French form | e.g. Japon, Allemagne |

- Translate ranks, titles and descriptive words. A translated title goes before the name.
- Names never change. Elide the word before a name normally (`l’escadrille HOTARU`, `d’Ibuki`).
- Record any name you had to work around in the chunk report.

## 3. Ranks and forms of address

| English | Translation | Abbreviation / address form |
|---|---|---|
| Cadet | Cadet (fem. Cadette) | Cdt |
| 2nd Lt. / Second Lieutenant | Sous-lieutenant (fem. Sous-lieutenante) | Slt |
| 1st Lt. / First Lieutenant | Lieutenant (fem. Lieutenante) | Lt |
| Capt. / Captain | Capitaine | Capt |
| Maj. / Major | Major (fem. Majore) | Maj — never `Commandant` |
| Lt. Col. / Lieutenant Colonel | Lieutenant-colonel (fem. Lieutenante-colonelle) | Lcol |
| Col. / Colonel | Colonel (fem. Colonelle) | Col |
| Maj. Gen. / Major General | Major-général (fem. Majore-générale) | Mgén — address as `Général` |
| Corporal | Caporal (fem. Caporale) | Cpl |

- Canadian Armed Forces usage: address superiors by rank alone or rank + surname (`Capitaine`, `Colonel Kuze`), or `Monsieur`/`Madame`
  for `Sir`/`Ma'am`. Never use the French army's `mon capitaine`, `mon colonel`.
- Use the feminine rank for women (`la lieutenante Yashiro`, `la capitaine Kurenai`). Superiors address cadets by surname or as
  `Cadet`/`Cadette`. Canadian rank abbreviations take no period.

## 4. Core terminology

Keep these forms consistent; inflect them as the sentence requires. The regex targets in `work/config.json` are matched against
lowercase text with accents removed.

### Game and UI

| English | Translation | Notes |
|---|---|---|
| Never Die in Vain | unchanged | title; never translate it |
| settings | Paramètres |  |
| single player / multiplayer | Solo / Multijoueur |  |
| playtesting | Essai de jeu |  |
| developer menu | Menu de développement |  |
| mods | Mods |  |
| credits | Crédits |  |
| sortie | Sortie | same word as English; HUD `SORTIE`; verb `partir en sortie` |
| mission | Mission | distinguish from sortie and opération |
| operation | Opération |  |
| mission board | Tableau des missions |  |
| briefing / debrief | Breffage / Débreffage |  |
| wing | Escadre | formation/group, e.g. `l’escadre de la capitaine Kurenai`; a pilot's badge is `ailes` |
| flight | Escadrille | e.g. `escadrille HOTARU`; use `vol` only for literal flying |
| wingman / wingmate | Ailier (fem. Ailière) / Équipier (fem. Équipière) |  |
| flight lead | Chef d’escadrille (fem. Cheffe d’escadrille) | HUD `CHEF` |
| squadron / battalion / platoon | Escadron / Bataillon / Peloton |  |
| lobby / hangar / loadout | Salon / Hangar / Équipement |  |
| TSF model | Modèle de TSF |  |
| pilot / cadet | Pilote / Cadet (fem. Cadette) |  |
| simulator | Simulateur |  |
| mission complete | Mission accomplie |  |
| signal lost / machine down | Signal perdu / Machine abattue |  |
| objective / kills | Objectif / Éliminations |  |
| killed in action | Mort au combat | gender-neutral label: `Perte au combat` |
| causality glitch | Anomalie de causalité | setting name |

### TSF, BETA and combat

| English | Translation | Notes |
|---|---|---|
| Tactical Surface Fighter (TSF) | unchanged | keep `TSF` (masculine, `le TSF`); full term only where the source spells it out |
| BETA | BETA | unchanged; masculine plural (`les BETA`), never a plural `-s` |
| Soldier-class | Soldier |  |
| Warrior-class | Warrior |  |
| Tank-class | Tank |  |
| Grappler-class | Grappler |  |
| Destroyer-class | Destroyer |  |
| Laser-class | Laser | short HUD form `LASER` |
| Heavy Laser-class | Heavy Laser |  |
| Fort-class | Fort |  |
| caste / herd / horde / swarm / wave | Caste / Troupeau / Horde / Essaim / Vague |  |
| Hive | unchanged |  |
| jump unit | unchanged |  |
| jump mode | Mode saut |  |
| chaff / propellant / heat | Paillettes / Propergol / Chaleur | chaff is not a flare (`leurre thermique`) |
| safety / arms | Sécurité / Armement | weapon safety |
| SAFE / ARMED (weapon state on a display) | SÉCURITÉ / ARMÉ | also when another text quotes the HUD |
| terrain assist / formation lock / aim assist | Assistance terrain / Verrouillage de formation / Aide à la visée |  |
| soft lock / dash | Verrouillage souple / Ruée |  |
| assault cannon / 120 mm cannon | Canon d’assaut / Canon de 120 mm |  |
| shoulder pintles | Supports d’épaule | short HUD form `SUPPORTS` |
| supply pod / resupply | Capsule de ravitaillement / Ravitaillement |  |
| forward base / firebase / evacuation / convoy | Base avancée / Base de feu / Évacuation / Convoi | `convoi naval` when at sea |
| hardsuit / cockpit / sensor | Combinaison renforcée / Poste de pilotage / Capteur | short HUD form `POSTE` |
| Eight Minutes of Death / GIDS | Huit minutes de la mort / GIDS | keep `GIDS` |
| AI | IA | never `AI` |
| NOE / HAF / RTB / FARP / CP / HUD / FPS | unchanged | keep the acronyms |
| TSF OS / PEEPMASTER / COFEFE / Croaka-Cola / BETA-BASH | unchanged | brands and titles |

### Universe terms stay in English

**Decision (user, December 2026): BETA class names, `Hive`, `jump unit`, `Tactical Surface Fighter` and
callsigns stay in English, uninflected.** Russian players found the translated forms wrong.

- **Drop the `-class` postfix:** `Laser-class` is `Laser`, or `Lasers` when the source means several; `LASER-CLASS` is
  `LASER`. Otherwise keep the source's form, number and capitals: `Grapplers`, `jump units`. Write `Hive` with a capital in prose.
- This includes a bare name that means the BETA (`a Destroyer`, `Grapplers`). Ordinary tanks, fuel tanks,
  human soldiers, laser beams, laser warnings and the laser ceiling are translated.
- Short labels that can mean either (`TANK`, `TANKS`, `LASER`, `LASERS`, `SOLDIER`) stay in English.
- **Number callsigns:** a pilot or ship called by number stays in English: `Ferme-la, Three.` So does
  Kurenai's `fireflies`. Counts (`deux minutes`) and numbered places, boats and units (`Batterie Trois`) are translated.
- **Grammar:** BETA names are masculine and take the English plural: `le Laser`, `les Lasers`. `la Hive`, `la jump unit`.

### Places, units, operations

Keep the names unchanged; translate only the generic words around them, e.g. `escadrille HOTARU`, `escadre de la capitaine Kurenai`, `cheffe d’escadrille Kagari`.
Operation names stay exactly as in the source.

## 5. Special cases

- **Internal keys / debug / machine text:** if an entry is plainly a lookup key, code identifier or debug
  overlay, keep the English source unchanged and flag it in the chunk report; the coordinator adds it to a
  skip list. Do not translate it.
- **Acronym-only strings:** leave identical or empty (the game falls back to English). Add them to
  `skip_name_ids` if the validator should treat them as non-player.
- **Placeholders that are English grammar words** (`{their}`, `{her}`, `{them}`, `{HAS}`, `{THEY}`, `{s}`):
  rewrite the sentence naturally without them. Never leave an English pronoun/verb placeholder in a target-language sentence.
- **English plural suffix `%s`** (e.g. `%d sortie%s`): never drop or move the `%s`. A regular French noun can take it as its plural (`%d sortie%s`); otherwise keep the noun plus `%s` and flag the entry.
- **Shared English strings:** POT msgids are unique and have no `msgctxt`. Pick a translation that works in
  every context listed in `refs`; if two contexts conflict, note it for the coordinator.
- **Puns in card names:** follow section 2 for proper names; adapt card-name puns creatively.
- **Language-specific pitfalls:** Major is `Major` and Major General is `Major-général`; never `mon` + rank; no space before `?` and `!`; do not gender the unnamed player.
