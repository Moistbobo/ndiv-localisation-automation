# Glossary and style guide — Indonesian (id)

Status: **approved for the first translation pass.** These decisions are binding for translators. Keep
the glossary and the matching regex rules in `work/config.json` in sync; `consistency` checks the
rules against the catalogue.

## 1. Language and style

- **Language/script:** Modern Standard Indonesian (*Bahasa Indonesia*), Latin script, standard spelling
  (EYD/PUEBI). Use natural Indonesian with normal loanwords (`pilot`, `misi`, `operasi`, `simulator`,
  `kokpit`, `sensor`, `formasi`); do not invent stiff calques for established terms.
- **Register:** direct, military, cinematic Indonesian. Officers and NCOs speak plainly and formally;
  cadets and peers speak naturally without caricature. Match the English intensity; do not sanitise
  swearing — use natural Indonesian profanity of the same strength where the English is coarse.
  Narration and formal/lore text use standard Indonesian; radio chatter may be more clipped.
- **UI voice:** short labels are concise noun phrases (`Pengaturan`, `Mulai`, `Misi`, `Sorti`).
  Instructions are concise imperatives (`Pilih...`, `Tekan...`). Address the player as `Anda` in UI
  and settings descriptions; peers in dialogue use `kau`/`kamu`, superiors may use `Anda`/rank.
  Keep labels short enough for menus and the HUD.
- **Gender:** Indonesian has no grammatical gender and no gendered agreement. Use `dia`/`-nya` or
  repeat the name/title; avoid gendered words (`ia` is fine, but prefer neutral phrasing). Use
  `work/speaker_map.md` for who is speaking and their voice. In the story the player is Yuma (male,
  cadet, `Hotaru-4`); this needs no gender marking in Indonesian. In playtesting and multiplayer the
  player's pilot has no fixed gender: keep all wording neutral. For unknown speakers use neutral
  constructions.
- **Capitals and punctuation:** questions and exclamations use ASCII `?` and `!`. Use standard
  Indonesian punctuation: comma, period, colon, parentheses, `"..."` for quotes, `...` for ellipses.
  ALL-CAPS English labels become natural ALL-CAPS Indonesian labels (`PENGATURAN`, `MISI SELESAI`,
  `SORTI`); Latin acronyms and brand names keep their source capitalisation (`BETA`, `TSF`, `NOE`).
  Keep source symbols inside formats and placeholders.
- **Numbers and units:** keep numeric placeholders and format specifiers unchanged. Indonesian uses
  `.` for thousands and `,` for decimals in prose (`1.500`, `12,5`); never edit a number inside a
  format specifier. Keep short HUD unit symbols (`km`, `m`, `mm`, `s`, `%`) as in the source; write
  units normally in prose (`meriam 120 mm`, `delapan menit`).
- **Structure:** preserve exact placeholder order and spelling, newline counts, leading/trailing
  spaces, face tags (`[sad]`, `[happy]`, ...) and decorative Japanese. Rewrite around placeholders
  instead of moving them. Indonesian has no inflection, so names and terms slot in unchanged.
- **Japanese:** keep decorative Japanese titles and the Japanese line of bilingual subtitles;
  translate only the English component.

## 2. Proper names and callsigns

**Decision: proper names, callsigns, units, operations, places, models and brands stay exactly as in
the English source (Latin script) and are not translated or respelled.**

| English | In translation | Notes |
|---|---|---|
| Yuma Kirishima | Yuma Kirishima | protagonist, male, HOTARU-4 |
| Kagari, Tsukikage, Hayabusa, Kurenai, Shirasagi, Kogarashi, Ibuki, Shigure, Yashiro | unchanged | characters |
| Tachibana, Morishita, Ogata, Kurosawa, Iwasaki, Fujimura, Asakura, Kuze, Oba, Arima | unchanged | characters |
| Kitayama, Kashgar, Kamiyama, Osaka, Kyoto, ... | unchanged | places and bases; translate descriptive words around them, e.g. `Pangkalan Depan Kitayama` |
| TAKA, HOTARU, SHIDEN, Thunderbolts, FIREFLIES, Hall of Heroes | unchanged | units and named places; `Penerbangan Hotaru` keeps `Hotaru` |
| LASERJAGD, THE SEAWALL, REFUGEE EXTRACTION, SEARCH AND DESTROY, BEACHHEAD, THREE GROUPS, THE MINAMIDA LINE | unchanged | operation names |
| Type-77 Gekishin, Type-94 Shiranui, F-4J, F-15J, A-10, Type-79, Type-87, Type-92 | unchanged | model/weapon designations |
| PEEPMASTER, COFEFE, Croaka-Cola, BETA-BASH | unchanged | brands and game titles |
| Countries (Japan, Germany, ...) | normal Indonesian form, e.g. `Jepang`, `Jerman` | countries are translated |

- Translate ranks, titles and descriptive words; keep names unchanged. An Indonesian title normally
  precedes the name (`Kapten Kurenai`, `Letnan Yashiro`, `Kolonel Kuze`).
- Do not translate or respell names into Indonesian (`Yuma Kirishima`, not `Yuma Kirisima`).
  Record any name you had to work around in the chunk report.
- Kurenai's nickname for her pilots, `fireflies` (`FIREFLIES`), refers to Hotaru Flight: translate
  the common noun as `kunang-kunang` where it is used as a nickname or title, but keep `Hotaru` in
  callsigns (`Hotaru-4`, `Penerbangan Hotaru`).

## 3. Ranks and forms of address

| English | Translation | Abbreviation / address form |
|---|---|---|
| Cadet | Kadet | Kadet — address as `Kadet` or by name |
| 2nd Lt. / Second Lieutenant | Letnan Dua | Letda — address as `Letnan` or `Letda` + name |
| 1st Lt. / First Lieutenant | Letnan Satu | Lettu — address as `Letnan` or `Lettu` + name |
| Capt. / Captain | Kapten | Kapten — address as `Kapten` + name |
| Maj. / Major | Mayor | Mayor — address as `Mayor` + name |
| Lt. Col. / Lieutenant Colonel | Letnan Kolonel | Letkol — address as `Kolonel` or `Letkol` + name |
| Col. / Colonel | Kolonel | Kolonel — address as `Kolonel` + name |
| Maj. Gen. / Major General | Mayor Jenderal | Mayjen — address as `Jenderal` or `Mayjen` + name |
| Corporal | Kopral | Kopral — address as `Kopral` or by name |

- Indonesian ranks are gender-neutral; do not add feminine forms. Subordinates address superiors by
  rank + name or rank alone; superiors address cadets as `Kadet` or by name. Peers use names,
  callsigns or nicknames as fits the relationship.
- Keep rank abbreviations short in narrow HUD slots (`Letda`, `Lettu`, `Kapten`, `Mayor`, `Letkol`,
  `Kolonel`, `Mayjen`, `Kopral`).

## 4. Core terminology

Keep these forms consistent. Indonesian has no grammatical gender or plural inflection; use the same
form for singular and plural (reduplication only where it is natural, e.g. `teman-teman`), and rely on
context or numerals for plurality. The regex targets in `work/config.json` are matched
case-insensitively.

### Game and UI

| English | Translation | Notes |
|---|---|---|
| Never Die in Vain | unchanged | title; never translate the game title |
| settings | Pengaturan | UI |
| single player / multiplayer | Pemain tunggal / Multipemain | separate labels |
| playtesting | Uji coba | gameplay mode |
| developer menu | Menu pengembang | |
| mods | Mod | |
| credits | Kredit | |
| sortie | Sorti | verb form `melakukan sorti`; HUD `SORTI` |
| mission | Misi | distinguish from sortie and operation |
| operation | Operasi | |
| mission board | Papan misi | |
| briefing / debrief | Taklimat / Pasca-taklimat | UI labels |
| wing | Sayap | formation/group |
| flight | Penerbangan | e.g. `Penerbangan Hotaru`, `Penerbangan 2`; keep `Hotaru` Latin |
| wingman / wingmate | Wingman / pengiring | `wingman` is the usual term |
| flight lead | Pemimpin penerbangan | HUD may shorten to `PEMIMPIN` |
| lobby / hangar / loadout | Lobi / Hangar / Perlengkapan | short HUD form `PERLENGKAPAN` |
| TSF model | Model TSF | |
| pilot / cadet | Pilot / Kadet | |
| simulator | Simulator | |
| mission complete | Misi selesai | UI status |
| signal lost / machine down | Sinyal hilang / Mesin mati | HUD status labels |
| objective / kills | Sasaran / Kills | `kills` may stay `Kills` in HUD |
| killed in action | Gugur | status label; HUD `KIA` may stay `KIA` |
| causality glitch | Gangguan kausalitas | setting name |

### TSF, BETA and combat

| English | Translation | Notes |
|---|---|---|
| Tactical Surface Fighter (TSF) | unchanged | keep `TSF`; full English term only where the source spells it out |
| BETA | BETA | unchanged; no plural inflection |
| Soldier-class | Soldier | drop `-class`; HUD `SOLDIER` |
| Warrior-class | Warrior | HUD `WARRIOR` |
| Tank-class | Tank | HUD `TANK`; ordinary tanks are `tank` |
| Grappler-class | Grappler | HUD `GRAPPLER` |
| Destroyer-class | Destroyer | HUD `DESTROYER` |
| Laser-class | Laser | HUD `LASER` |
| Heavy Laser-class | Heavy Laser | HUD `HEAVY LASER` |
| Fort-class | Fort | HUD `FORT` |
| Reactor-class | Reactor | HUD `REACTOR` |
| caste / herd / horde / swarm / wave | Kasta / Kawanan / Gerombolan / Kerumunan / Gelombang | BETA collective nouns |
| Hive | unchanged | keep `Hive` |
| jump unit | unchanged | keep English |
| jump mode | Mode lompat | |
| NOE / HAF / RTB / FARP | NOE / HAF / RTB / FARP | keep the acronyms |
| chaff / propellant / heat | Chaff / Propelan / Panas | chaff = countermeasure, not `flare` |
| safety / arms | Pengaman / Senjata | safety = weapon safety |
| terrain assist / formation lock / aim assist | Bantuan medan / Kunci formasi / Bantuan bidik | |
| soft lock / dash | Kunci lunak / Dash | `dash` is the usual game term |
| assault cannon / 120 mm cannon | Meriam serbu / Meriam 120 mm | |
| shoulder pintles | Tumpuan bahu | short HUD form `TUMPUAN`; pintle (gun mount) distinct from pylon |
| pylon | Pilon | weapon hardpoint; distinct from pintle = `Tumpuan bahu` |
| supply pod / resupply | Pod pasokan / Pasokan ulang | |
| forward base / firebase / evacuation / convoy | Pangkalan depan / Pangkalan tembak / Evakuasi / Konvoi (road), Armada (naval) | choose convoy wording by context |
| hardsuit / cockpit / sensor | Pakaian tempur / Kokpit / Sensor | |
| TSF OS / PEEPMASTER / COFEFE / Croaka-Cola / BETA-BASH | unchanged | brands and titles |
| Eight Minutes of Death / GIDS | Delapan Menit Kematian / GIDS | translate the term, keep `GIDS` |
| AI | AI | keep `AI` in Latin |

### Universe terms stay in English

**Decision: BETA class names, `Hive`, `jump unit`, `Tactical Surface Fighter`, `TSF` and callsigns
stay in English, uninflected.** Indonesian has no case endings; slot the Latin name into the sentence
unchanged.

- **Drop the `-class` postfix:** `Laser-class` is `Laser`, or `Lasers` when the source means several;
  `LASER-CLASS` is `LASER`. Otherwise keep the source's form, number and capitals: `Grapplers`,
  `jump units`.
- This includes a bare name that means the BETA (`a Destroyer`, `Grapplers`). Ordinary tanks, fuel
  tanks, human soldiers, laser beams, laser warnings and the laser ceiling are translated.
- Short labels that can mean either (`TANK`, `TANKS`, `LASER`, `LASERS`, `SOLDIER`) stay in English.
- **Number callsigns:** a pilot or ship called by number stays in English (`Cut the chatter, Three.`).
  So does Kurenai's `fireflies` as a nickname. Counts (`two minutes`) and numbered places, boats and
  units (`Hangar Four`, `Battery Two`) are translated (`Hangar Empat`, `Baterai Dua`).

### Places, units, operations

Keep the names unchanged; translate only the generic words around them, e.g. `Pangkalan Depan
Kitayama`, `Penerbangan Hotaru`, `Sayap Kurenai`, `Kapten Kagari`. Operation names stay exactly as in
the source.

## 5. Special cases

- **Internal keys / debug / machine text:** if an entry is plainly a lookup key, code identifier or
  debug overlay, keep the English source unchanged and flag it in the chunk report. Do not translate it.
- **Acronym-only strings:** leave identical or empty (the game falls back to English). Add them to
  `skip_name_ids` only if the validator should treat them as non-player. `CP`, `HUD`, `FPS`, `OK`,
  `KIA` stay as in the source; `AI` stays `AI`.
- **Placeholders that are English grammar words** (`{their}`, `{her}`, `{them}`, `{HAS}`, `{THEY}`,
  `{s}`): rewrite the sentence naturally without them. Never leave an English pronoun or verb
  placeholder in an Indonesian sentence.
- **English plural suffix `%s`** (e.g. `%d sortie%s`): Indonesian nouns do not inflect for plural, so
  keep the Indonesian noun plus `%s` (`%d sorti%s`) and flag the entry for a possible code-side fix;
  never drop or move the `%s`.
- **Shared English strings:** POT msgids are unique and have no `msgctxt`. Pick a translation that
  works in every context listed in `refs`; if two contexts conflict, note it for the coordinator.
- **Puns in card names:** follow section 2 for proper names; adapt card-name puns creatively in
  Indonesian where the glossary allows it.
- **Language-specific pitfalls:** do not respell Latin names; do not add gendered words or pronouns;
  keep `AI` as `AI`; keep BETA classes in English without `-class`; keep `pintle` = `Tumpuan bahu`
  distinct from `pylon` = `Pilon`; use standard Indonesian (`Anda` in UI, `kau`/`kamu` in peer
  dialogue); ALL-CAPS labels become natural ALL-CAPS Indonesian labels; Indonesian has no plural
  inflection on nouns or verbs.
- **Versioned files:** the active game file follows `<install_filename>` in `work/config.json`
  (`Bahasa Indonesia_<version>.po`). Never rename an existing `.po`; optional archive copies go to
  `releases/<lang>_<version>.po` only.
