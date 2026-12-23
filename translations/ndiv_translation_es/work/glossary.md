# Glossary and style guide — Spanish (es)

Status: **approved for the first translation pass.** These decisions are binding for translators. Keep
the glossary and the matching regex rules in `work/config.json` in sync; `consistency` checks the
rules against the catalogue.

## 1. Language and style

- **Language/script:** Neutral Latin American Spanish, Latin script, standard RAE spelling (accents,
  `ñ`, `ü` where required). Use neutral vocabulary understood across the Americas: `computadora`,
  `celular`, `auto`, `videojuego`. Never use `vosotros`/`os` or Spain-only forms (`ordenador`, `vale`,
  `coger`, `móvil`, `fichero`). Do not use regional slang that only one country understands.
- **Register:** direct, military, cinematic, natural Spanish. Use `tú` for peers and the player, and
  `usted` toward superiors and in formal situations. Officers speak formally but plainly (rank +
  surname, `señor`/`señora`, `mi Capitana`); peers and cadets speak colloquially but not
  caricaturally. Swearing is allowed where the English is coarse; use natural Latin American swear
  words and keep the intensity.
- **UI voice:** short labels are nominal (`Configuración`, `Hangar`, `Salida`); instructions are concise
  `tú` imperatives (`Selecciona...`, `Pulsa R`, `Mantén...`). Keep labels short enough for menus and the
  HUD, and use the same person everywhere in UI hints and settings descriptions.
- **Gender:** Spanish marks gender on articles, nouns, adjectives, participles and pronouns. Use
  `work/speaker_map.md` for named characters (Yuma, Kagari, Tsukikage, Hayabusa, Kurenai, Shirasagi,
  Kogarashi, Ibuki, Shigure, Yashiro, Tachibana, Morishita, Kurosawa, Asakura are female; Kuze, Arima,
  Oba, Ogata, Iwasaki, Fujimura are male; generic radio voices are neutral). Female officers take
  feminine forms where they exist (`Capitana Kurenai`; `Teniente Yashiro`, `Mayor Oba`, `Coronel`,
  `General` and `Cadete` are common gender). In story text the player is Yuma (female), so feminine
  agreement about her is correct. In playtesting and multiplayer the player's pilot has no fixed
  gender: rewrite around adjectives, participles and articles that would agree with the player (e.g.
  `Aeronave derribada`, `¿Te eyectaste?`, `Unidad perdida`, `¿Piloto a bordo?`) and use impersonal or
  noun-subject constructions rather than guessing `o`/`a`. Never write `estás listo` or similar for the
  unnamed player. For unknown speakers use neutral constructions such as `el piloto debe...`.
- **Capitals and punctuation:** questions and exclamations use Spanish opening marks `¿...?` and
  `¡...!`; ASCII `?` and `!` are the correct closing marks. Use curly double quotes `“...”` in prose,
  em dash `—` for dialogue breaks, and `...` or `…` for ellipses (match the source's style). Never use
  English straight quotes in prose. **Keep Spanish accents in ALL-CAPS labels** (`MISIÓN`,
  `CONFIGURACIÓN`, `SALIDA`, `SÍ`, `NO`); ALL-CAPS source labels stay ALL-CAPS in Spanish, and
  mixed-case sentences use normal sentence case. Keep source symbols inside formats and placeholders.
- **Numbers and units:** keep numeric placeholders and format specifiers unchanged. In prose use a
  decimal point (`0.5 s`) and a comma for thousands, as in the source; never edit a number inside a
  format specifier. Keep short HUD unit symbols (`km`, `m`, `mm`, `s`, `%`) as in the source; write
  units normally in prose.
- **Structure:** preserve exact placeholder order and spelling, newline counts, leading/trailing
  spaces, face tags (`[sad]`, `[happy]`, ...) and decorative Japanese. Rewrite around placeholders
  instead of moving or declining them.
- **Japanese:** keep decorative Japanese titles and the Japanese line of bilingual subtitles;
  translate only the English component.

## 2. Proper names and callsigns

**Decision: proper names, callsigns, units, operations, models and brands stay exactly as in the
English source (Latin script, no Spanish accents added) and are not translated.**

| English | In translation | Notes |
|---|---|---|
| Yuma Kirishima | Yuma Kirishima | protagonist, female, HOTARU-4 |
| Kagari, Tsukikage, Hayabusa, Kurenai, Shirasagi, Kogarashi, Ibuki, Shigure, Yashiro | unchanged | characters |
| Tachibana, Morishita, Ogata, Kurosawa, Iwasaki, Fujimura, Asakura, Kuze, Oba, Arima | unchanged | characters |
| Kitayama, Kashgar, Kamiyama, Osaka, Kyoto, ... | unchanged | places and bases; translate descriptive words around them, e.g. `Base Avanzada Kitayama` |
| TAKA, HOTARU, SHIDEN, Thunderbolts, FIREFLIES, Hall of Heroes | unchanged | units, nicknames, named places |
| LASERJAGD, THE SEAWALL, REFUGEE EXTRACTION, SEARCH AND DESTROY, BEACHHEAD, THREE GROUPS, THE MINAMIDA LINE | unchanged | operation names |
| Type-77 Gekishin, Type-94 Shiranui, F-4J, F-15J, A-10, Type-79, Type-87, Type-92 | unchanged | model/weapon designations |
| PEEPMASTER, COFEFE, Croaka-Cola, BETA-BASH | unchanged | brands and game titles |
| Countries (Japan, Germany, ...) | normal Spanish form, e.g. `Japón`, `Alemania` | countries are translated |

- Translate ranks, titles and descriptive words; keep names unchanged. A translated title normally
  precedes the name (`Capitana Kurenai`, `Teniente Yashiro`, `Mayor Oba`). Female `Capitán` is
  `Capitana`; `Teniente`, `Mayor`, `Coronel`, `General` and `Cadete` are common-gender forms.
- Spanish articles and prepositions before names in running prose (`la Capitana Kurenai`,
  `la Escuadrilla HOTARU`) are normal, but the name itself never changes and takes no Spanish suffix.
- Record any name you had to work around in the chunk report.

## 3. Ranks and forms of address

| English | Translation | Abbreviation / address form |
|---|---|---|
| Cadet | Cadete | Cad. — address a cadet as `Cadete` or by surname |
| 2nd Lt. / Second Lieutenant | Subteniente | Subtte. |
| 1st Lt. / First Lieutenant | Teniente | Tte. — address as `Teniente` |
| Capt. / Captain | Capitán (fem. Capitana) | Cap. — address as `Capitán`/`Capitana`, `mi Capitana` or `señor(a)` |
| Maj. / Major | Mayor | My. — address as `Mayor` or `señor(a)` |
| Lt. Col. / Lieutenant Colonel | Teniente coronel | Tte. Cnel. — address as `Coronel` or `Teniente coronel` |
| Col. / Colonel | Coronel | Cnel. — address as `Coronel` or `señor(a)` |
| Maj. Gen. / Major General | Mayor general | My. Gral. — address as `General` or `señor(a)` |
| Corporal | Cabo | Cbo. |

- Subordinates address superiors by rank + surname, by rank alone (`Capitana`, `Mayor`, `Coronel`,
  `General`), or with `señor`/`señora` (optionally + rank, `mi Capitana`) when the English is
  deferential. Superiors address cadets as `Cadete` or by surname. Peers use first names or callsigns.
  Keep rank abbreviations in narrow HUD slots.
- Use feminine forms only for female officers where a distinct form exists (`Capitana Kurenai`);
  never invent feminine forms for common-gender ranks (`Teniente`, `Mayor`, `Coronel`, `General`,
  `Cadete`, `Cabo`).

## 4. Core terminology

Keep these forms consistent. Accents and gender/number inflection follow normal Spanish grammar, but
the glossary form is the preferred one; the regex targets in `work/config.json` are matched against
accent-stripped lowercase text (e.g. `misión` → `mision`, `operación` → `operacion`,
`escuadrilla` → `escuadrilla`).

### Game and UI

| English | Translation | Notes |
|---|---|---|
| Never Die in Vain | unchanged | title; never translate the game title |
| settings | Configuración | UI |
| single player / multiplayer | Un jugador / Multijugador | separate labels |
| playtesting | Prueba de juego | HUD `PRUEBA DE JUEGO` |
| developer menu | Menú de desarrollador | |
| mods | Mods | |
| credits | Créditos | |
| sortie | Salida | verb `salir de misión`; HUD `SALIDA`; never `surtida` |
| mission | Misión | distinguish from salida and operación |
| operation | Operación | |
| mission board | Tablero de misiones | |
| briefing / debrief | Briefing / Debriefing | UI labels; in prose `informe previo` / `informe posterior` |
| wing | Ala | formation/group, e.g. `el Ala de la Capitana Kurenai` |
| flight | Escuadrilla | e.g. `Escuadrilla TAKA`, `Escuadrilla Hotaru`; name unchanged; use `vuelo` only for a literal test flight (`vuelo de prueba`) |
| wingman / wingmate | Compañero de ala / Compañero de escuadrilla | feminine `compañera` when referring to a woman |
| flight lead | Líder de escuadrilla | HUD `LÍDER` |
| lobby / hangar / loadout | Vestíbulo / Hangar / Equipamiento | |
| TSF model | Modelo de TSF | |
| pilot / cadet | Piloto / Cadete | |
| simulator | Simulador | |
| mission complete | Misión cumplida | |
| signal lost / machine down | Señal perdida / Máquina derribada | |
| objective / kills | Objetivo / Derribos | kills = `derribos`, standard game term |
| killed in action | Muerto en combate | status label; neutral alternative `Baja en combate` |
| causality glitch | Fallo de causalidad | setting name |

### TSF, BETA and combat

| English | Translation | Notes |
|---|---|---|
| Tactical Surface Fighter (TSF) | unchanged | keep `TSF`; give the full term only where the source spells it out |
| BETA | BETA | unchanged; treat as masculine plural in prose (`los BETA`, `BETA derribados`), no plural `-s` |
| Soldier-class | Soldier | |
| Warrior-class | Warrior | |
| Tank-class | Tank | |
| Grappler-class | Grappler | |
| Destroyer-class | Destroyer | |
| Laser-class | Laser | short HUD form `LASER` |
| Heavy Laser-class | Heavy Laser | |
| Fort-class | Fort | |
| caste / herd / horde / swarm / wave | Casta / Manada / Horda / Enjambre / Oleada | |
| Hive | unchanged | |
| jump unit | unchanged | |
| jump mode | Modo de salto | |
| NOE / HAF / RTB / FARP | NOE / HAF / RTB / FARP | keep the acronyms |
| chaff / propellant / heat | Chaff / Propelente / Calor | chaff stays `Chaff` (countermeasure, not flare/`bengala`) |
| safety / arms | Seguro / Armamento | safety = seguro de armas |
| terrain assist / formation lock / aim assist | Asistencia de terreno / Bloqueo de formación / Asistencia de puntería | |
| soft lock / dash | Bloqueo suave / Impulso | |
| assault cannon / 120 mm cannon | Cañón de asalto / Cañón de 120 mm | |
| shoulder pintles | Soportes de hombro | short HUD form may be `SOPORTES` |
| supply pod / resupply | Cápsula de suministros / Reabastecimiento | |
| forward base / firebase / evacuation / convoy | Base avanzada / Base de fuego / Evacuación / Convoy | `convoy` for land and sea; add `naval` when the source specifies it |
| hardsuit / cockpit / sensor | Traje reforzado / Cabina / Sensor | |
| TSF OS / PEEPMASTER / COFEFE / Croaka-Cola / BETA-BASH | unchanged | brands and titles |
| Eight Minutes of Death / GIDS | Ocho Minutos de Muerte / GIDS | translate the term, keep `GIDS` |
| AI | IA | Spanish acronym for artificial intelligence; never `AI` in prose |

### Universe terms stay in English

**Decision (user, December 2026): BETA class names, `Hive`, `jump unit`, `Tactical Surface Fighter` and
callsigns stay in English, uninflected.** Russian players found the translated forms wrong.

- **Drop the `-class` postfix:** `Laser-class` is `Laser`, or `Lasers` when the source means several; `LASER-CLASS` is
  `LASER`. Otherwise keep the source's form, number and capitals: `Grapplers`, `jump units`. Write `Hive` with a capital in prose.
- This includes a bare name that means the BETA (`a Destroyer`, `Grapplers`). Ordinary tanks, fuel tanks,
  human soldiers, laser beams, laser warnings and the laser ceiling are translated.
- Short labels that can mean either (`TANK`, `TANKS`, `LASER`, `LASERS`, `SOLDIER`) stay in English.
- **Number callsigns:** a pilot or ship called by number stays in English: `Basta de charla, Three.` So does
  Kurenai's `fireflies`. Counts (`dos minutos`) and numbered places, boats and units (`Batería Tres`) are translated.
- **Grammar:** BETA names are masculine and take the English plural: `el Laser`, `los Lasers`. `la Hive`, `la jump unit`.

### Places, units, operations

Keep the names unchanged; translate only the generic words around them, e.g. `Base Avanzada Kitayama`,
`Escuadrilla HOTARU`, `Ala de la Capitana Kurenai`, `Líder de escuadrilla Kagari`. Operation names
stay exactly as in the source.

## 5. Special cases

- **Internal keys / debug / machine text:** if an entry is plainly a lookup key, code identifier or
  debug overlay, keep the English source unchanged and flag it in the chunk report. Do not translate it.
- **Acronym-only strings:** leave identical or empty (the game falls back to English). Add them to
  `skip_name_ids` only if the validator should treat them as non-player. `CP`, `HUD`, `FPS`, `OK` stay as
  in the source; `AI` becomes `IA`.
- **Placeholders that are English grammar words** (`{their}`, `{her}`, `{them}`, `{HAS}`, `{THEY}`,
  `{s}`): rewrite the sentence naturally without them and report the index for
  `placeholder_exceptions`. Never leave an English pronoun or verb placeholder in a Spanish sentence.
- **English plural suffix `%s`** (e.g. `%d sortie%s`): the `%s` slot must stay in place. A Spanish noun
  ending in a vowel can take it as its plural (`%d salida%s`); for other nouns keep the Spanish noun
  plus `%s` and flag the entry for a possible code-side fix; never drop or move the `%s`.
- **Shared English strings:** POT msgids are unique and have no `msgctxt`. Pick a translation that works
  in every context listed in `refs`; if two contexts conflict, note it for the coordinator.
- **Puns in card names:** follow section 2 for proper names; adapt card-name puns creatively in Spanish
  where the glossary allows it.
- **Language-specific pitfalls:** never use `vosotros`/`os` or Spain-only vocabulary; use `¿` and `¡`
  in questions and exclamations; keep accents in ALL-CAPS labels; do not gender the
  playtesting/multiplayer player; write `IA`, not `AI`; keep `BETA` uninflected in number; do not write
  `surtida`.
- **Versioned files:** the active game file follows `<install_filename>` in `work/config.json`
  (`Español_<version>.po`). Never rename an existing `.po`; optional archive copies go to
  `releases/<lang>_<version>.po` only.
