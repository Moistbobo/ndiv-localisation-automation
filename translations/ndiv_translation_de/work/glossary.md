# Glossary and style guide — German (de)

Status: **ready for the first translation pass.** These decisions are binding for translators. Keep the glossary and the
matching regex rules in `work/config.json` in sync; `consistency` checks the rules against the catalogue.

## 1. Language and style

- **Language/script:** Standard German of Germany, current official spelling (`ß` and umlauts; never `ss`/`ae` substitutes).
- **Register:** direct, military, cinematic. Use `du` among peers, cadets, family and friends; `Sie` toward superiors and in
  formal radio traffic. Officers address cadets with `Sie` in formal scenes and `du` where the English is personal or teasing;
  Kurenai uses `du` with her cadets. Swearing keeps the intensity of the English and must sound like natural German.
- **UI voice:** short labels are nominal (`Einstellungen`, `Hangar`); instructions address the player as `du` with concise
  imperatives (`Wähle ...`, `Drücke R`, `Halte ...`). German runs long: prefer short compounds in HUD labels.
- **Gender:** named characters follow `work/speaker_map.md`; Yuma is female in the story. In playtesting and multiplayer the
  player's pilot has no fixed gender: rephrase (`Bereit?`, `Maschine verloren`, `Besatzung`) instead of guessing. Do not use
  gender stars, colons or slashes (`Pilot*in`, `Pilot:in`).
- **Capitals and punctuation:** capitalise nouns. ALL-CAPS labels stay ALL-CAPS with umlauts (`ÜBUNG`); write `ß` as `SS` in
  ALL-CAPS. Quotation marks are „...“, inner ones ‚...‘. Use the spaced en dash ` – ` for breaks in prose. ASCII `?` and `!`.
  Hyphenate compounds with names, numbers and acronyms (`TSF-Pilot`, `120-mm-Kanone`, `BETA-Horde`).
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
| Kitayama, Kashgar, Kamiyama, Osaka, Kyoto, ... | unchanged | places and bases; translate descriptive words around them, e.g. `Vorgeschobene Basis Kitayama` |
| TAKA, HOTARU, SHIDEN, Thunderbolts, FIREFLIES, Hall of Heroes | unchanged | units, nicknames, named places |
| LASERJAGD, THE SEAWALL, REFUGEE EXTRACTION, SEARCH AND DESTROY, BEACHHEAD, THREE GROUPS, THE MINAMIDA LINE | unchanged | operation names |
| Type-77 Gekishin, Type-94 Shiranui, F-4J, F-15J, A-10, Type-79, Type-87, Type-92 | unchanged | model/weapon designations |
| PEEPMASTER, COFEFE, Croaka-Cola, BETA-BASH | unchanged | brands and game titles |
| Countries (Japan, Germany, ...) | normal German form | e.g. Japan, Deutschland |

- Translate ranks, titles and descriptive words. A translated title goes before the name.
- Write names without translation. A genitive `-s` directly on a name is allowed only if the name stays recognisable; prefer
  `von` + name or a compound (`der Verband von Hauptmann Kurenai`).
- Record any name you had to work around in the chunk report.

## 3. Ranks and forms of address

| English | Translation | Abbreviation / address form |
|---|---|---|
| Cadet | Kadett (fem. Kadettin) | Kad. |
| 2nd Lt. / Second Lieutenant | Leutnant | Lt. |
| 1st Lt. / First Lieutenant | Oberleutnant | Oblt. |
| Capt. / Captain | Hauptmann | Hptm. — also for women; never `Hauptfrau` |
| Maj. / Major | Major | Maj. |
| Lt. Col. / Lieutenant Colonel | Oberstleutnant | Oberstlt. |
| Col. / Colonel | Oberst | O. |
| Maj. Gen. / Major General | Generalmajor | GenMaj. |
| Corporal | Obergefreiter (fem. Obergefreite) | OGefr. |

- Subordinates address superiors as `Herr`/`Frau` + rank (`Frau Hauptmann`, `Herr Oberst`; for generals `Herr General`).
  `Sir`/`Ma'am` become the same forms or a plain `Jawohl`. Superiors address cadets by surname or as `Kadett`/`Kadettin`.
- Rank words do not change for women except `Kadettin` and `Obergefreite`; pronouns follow the person
  (`Hauptmann Kurenai ... sie`).

## 4. Core terminology

Keep these forms consistent; inflect them as the sentence requires. The regex targets in `work/config.json` are matched against
lowercase text with accents removed.

### Game and UI

| English | Translation | Notes |
|---|---|---|
| Never Die in Vain | unchanged | title; never translate it |
| settings | Einstellungen |  |
| single player / multiplayer | Einzelspieler / Mehrspieler |  |
| playtesting | Spieltest |  |
| developer menu | Entwicklermenü |  |
| mods | Mods |  |
| credits | Mitwirkende |  |
| sortie | Einsatz | HUD `EINSATZ` |
| mission | Mission | never `Einsatz`, which is sortie |
| operation | Operation |  |
| mission board | Missionstafel |  |
| briefing / debrief | Einsatzbesprechung / Nachbesprechung | HUD `BRIEFING` / `DEBRIEFING` |
| wing | Verband | the player's group; not the literal `Flügel`; a pilot's badge is `Schwinge` |
| flight | Schwarm | four machines, e.g. `Schwarm HOTARU`; use `Flug` only for literal flying |
| wingman / wingmate | Flügelmann / Flügelleute | for a named woman `Flügelfrau` |
| flight lead | Schwarmführer (fem. Schwarmführerin) | HUD `FÜHRUNG` only if space forces it |
| squadron / battalion / platoon | Staffel / Bataillon / Zug |  |
| lobby / hangar / loadout | Lobby / Hangar / Ausrüstung |  |
| TSF model | TSF-Modell |  |
| pilot / cadet | Pilot (fem. Pilotin) / Kadett (fem. Kadettin) |  |
| simulator | Simulator |  |
| mission complete | Mission erfüllt |  |
| signal lost / machine down | Signal verloren / Maschine zerstört |  |
| objective / kills | Ziel / Abschüsse |  |
| killed in action | Gefallen |  |
| causality glitch | Kausalitätsfehler | setting name |

### TSF, BETA and combat

| English | Translation | Notes |
|---|---|---|
| Tactical Surface Fighter (TSF) | unchanged | keep `TSF` (masculine, `der TSF`); full term only where the source spells it out |
| BETA | BETA | unchanged; plural in prose (`die BETA`), no ending |
| Soldier-class | Soldier |  |
| Warrior-class | Warrior |  |
| Tank-class | Tank |  |
| Grappler-class | Grappler |  |
| Destroyer-class | Destroyer |  |
| Laser-class | Laser | short HUD form `LASER` |
| Heavy Laser-class | Heavy Laser |  |
| Fort-class | Fort |  |
| caste / herd / horde / swarm / wave | Kaste / Herde / Horde / Pulk / Welle | never `Schwarm` for BETA: it means flight here |
| Hive | unchanged |  |
| jump unit | unchanged |  |
| jump mode | Sprungmodus |  |
| chaff / propellant / heat | Düppel / Treibstoff / Hitze | chaff is not a flare (`Leuchtkörper`) |
| safety / arms | Sicherung / Bewaffnung | weapon safety |
| SAFE (weapon state on a display) | GESICHERT | never `SICHER`, which means free from danger; `ARMED` is `SCHARF` |
| terrain assist / formation lock / aim assist | Geländeassistent / Formationsbindung / Zielhilfe |  |
| soft lock / dash | Weiche Zielerfassung / Sprint |  |
| assault cannon / 120 mm cannon | Sturmkanone / 120-mm-Kanone |  |
| shoulder pintles | Schulterlafetten | short HUD form `LAFETTEN` |
| supply pod / resupply | Versorgungskapsel / Nachschub |  |
| forward base / firebase / evacuation / convoy | Vorgeschobene Basis / Feuerbasis / Evakuierung / Konvoi | `Geleitzug` for ships |
| hardsuit / fortified suit | Panzeranzug | the same suit, always this name |
| cockpit / sensor | Cockpit / Sensor |  |
| Eight Minutes of Death / GIDS | Acht Minuten des Todes / GIDS | keep `GIDS` |
| AI | KI | never `AI` |
| NOE / HAF / RTB / FARP / CP / HUD / FPS | unchanged | keep the acronyms |
| TSF OS / PEEPMASTER / COFEFE / Croaka-Cola / BETA-BASH | unchanged | brands and titles |

### Universe terms stay in English

**Decision (user, December 2026): BETA class names, `Hive`, `jump unit`, `Tactical Surface Fighter` and
callsigns stay in English.** Russian players found the translated forms wrong.

- **Drop the `-class` postfix:** `Laser-class` is `Laser`, with the German plural (see Grammar); `LASER-CLASS` is `LASER`.
  Write `Hive` with a capital in prose.
- This includes a bare name that means the BETA (`a Destroyer`, `Grapplers`). Ordinary tanks, fuel tanks,
  human soldiers, laser beams, laser warnings and the laser ceiling are translated.
- Short labels that can mean either (`TANK`, `TANKS`, `LASER`, `LASERS`, `SOLDIER`) stay in English.
- **Number callsigns:** a pilot or ship called by number stays in English: `Schluss mit dem Gequatsche, Three.` So does
  Kurenai's `fireflies`. Counts (`zwei Minuten`) and numbered places, boats and units (`Batterie Drei`) are translated.
- **Grammar:** names are masculine (`der Laser`, `der Grappler`), except `das Fort`; `das Hive`, `die Jump-Unit`.
  Plurals follow German: `die Laser`, `die Grappler`, `die Destroyer`, `die Tanks`, `die Forts`; add the dative `-n`
  (`mit Grapplern`) and the genitive `-s`. Hyphenate compounds (`Laser-Gruppe`, `Hive-Eingang`, `Jump-Units`).

### Places, units, operations

Keep the names unchanged; translate only the generic words around them, e.g. `Schwarm HOTARU`, `Verband von Hauptmann Kurenai`, `Schwarmführerin Kagari`.
Operation names stay exactly as in the source.

## 5. Special cases

- **Internal keys / debug / machine text:** if an entry is plainly a lookup key, code identifier or debug
  overlay, keep the English source unchanged and flag it in the chunk report; the coordinator adds it to a
  skip list. Do not translate it.
- **Acronym-only strings:** leave identical or empty (the game falls back to English). Add them to
  `skip_name_ids` if the validator should treat them as non-player.
- **Placeholders that are English grammar words** (`{their}`, `{her}`, `{them}`, `{HAS}`, `{THEY}`, `{s}`):
  rewrite the sentence naturally without them. Never leave an English pronoun/verb placeholder in a target-language sentence.
- **English plural suffix `%s`** (e.g. `%d sortie%s`): never drop or move the `%s`. Many German plurals do not take `-s`; use a form that reads acceptably with the `%s` left in place (`%d Einsatz%s` is wrong), for example an abbreviation before it, and flag the entry.
- **Shared English strings:** POT msgids are unique and have no `msgctxt`. Pick a translation that works in
  every context listed in `refs`; if two contexts conflict, note it for the coordinator.
- **Puns in card names:** follow section 2 for proper names; adapt card-name puns creatively.
- **Language-specific pitfalls:** `Schwarm` is always a flight and `Pulk` a BETA swarm; `Einsatz` is a sortie and `Mission` a mission; watch the HUD length of compounds; do not gender the unnamed player.
