# Glossary and style guide — Polish (pl)

Status: **ready for the first translation pass.** These decisions are binding for translators. Keep the glossary and the
matching regex rules in `work/config.json` in sync; `consistency` checks the rules against the catalogue.

## 1. Language and style

- **Language/script:** standard modern Polish with full diacritics (`ą ć ę ł ń ó ś ź ż`), also in ALL-CAPS.
- **Register:** direct, military, cinematic. Peers, cadets and family use `ty` forms; subordinates use `pan`/`pani` + rank toward
  superiors. Officers address cadets by surname or rank with second-person singular commands. Swearing keeps the intensity of the
  English and must sound like natural Polish. Avoid English word order and needless pronouns.
- **UI voice:** short labels are nominal (`Ustawienia`, `Hangar`); instructions are second-person singular imperatives
  (`Wybierz...`, `Naciśnij R`, `Przytrzymaj...`).
- **Gender:** Polish marks gender in past tense, conditional, adjectives and participles. Named characters follow
  `work/speaker_map.md`; Yuma is female in the story (`byłam`, `zrobiłaś`). In playtesting and multiplayer the player's pilot has no
  fixed gender: use present tense, imperatives, `-no`/`-to` forms or nouns (`Utracono maszynę`, `Gotowość?`), never `zrobiłeś` or
  `zrobiłeś/aś`. Keep unknown speakers neutral in the same way.
- **Capitals and punctuation:** sentence case in labels and titles unless the source is ALL-CAPS. Quotation marks are „...”, inner
  ones «...». Use the spaced en dash ` – ` for breaks in prose. ASCII `?` and `!`. Put commas before subordinate clauses.
- **Numerals:** `%d` is followed by different noun forms (1 wylot, 2 wyloty, 5 wylotów). Prefer constructions that work for any
  number, such as `Wyloty: %d`, whenever the placeholder order allows it.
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
| Kitayama, Kashgar, Kamiyama, Osaka, Kyoto, ... | unchanged | places and bases; translate descriptive words around them, e.g. `Wysunięta baza Kitayama` |
| TAKA, HOTARU, SHIDEN, Thunderbolts, FIREFLIES, Hall of Heroes | unchanged | units, nicknames, named places |
| LASERJAGD, THE SEAWALL, REFUGEE EXTRACTION, SEARCH AND DESTROY, BEACHHEAD, THREE GROUPS, THE MINAMIDA LINE | unchanged | operation names |
| Type-77 Gekishin, Type-94 Shiranui, F-4J, F-15J, A-10, Type-79, Type-87, Type-92 | unchanged | model/weapon designations |
| PEEPMASTER, COFEFE, Croaka-Cola, BETA-BASH | unchanged | brands and game titles |
| Countries (Japan, Germany, ...) | normal Polish form | e.g. Japonia, Niemcy |

- Translate ranks, titles and descriptive words. A translated title goes before the name.
- Never add Polish case endings to a name (`Kurosawa`, not `Kurosawy`). Put the case on a title or common noun before it
  (`skrzydło kapitan Kurenai`, `rozkaz pułkownika Kuze`).
- Record any name you had to work around in the chunk report.

## 3. Ranks and forms of address

| English | Translation | Abbreviation / address form |
|---|---|---|
| Cadet | Kadet (fem. Kadetka) | kdt. |
| 2nd Lt. / Second Lieutenant | Podporucznik | ppor. |
| 1st Lt. / First Lieutenant | Porucznik | por. |
| Capt. / Captain | Kapitan | kpt. |
| Maj. / Major | Major | mjr |
| Lt. Col. / Lieutenant Colonel | Podpułkownik | ppłk |
| Col. / Colonel | Pułkownik | płk |
| Maj. Gen. / Major General | Generał dywizji | gen. dyw. — address as `panie generale` |
| Corporal | Kapral | kpr. |

- Address superiors as `panie` + vocative for men (`panie pułkowniku`, `panie majorze`) and `pani` + uninflected rank for women
  (`pani kapitan`, `pani porucznik`). `Sir`/`Ma'am` follow the same rule. Superiors address cadets by surname or as `kadecie`/`kadetko`.
- Ranks of women stay in the masculine base form and are not declined (`kapitan Kurenai powiedziała`, `rozkaz porucznik Yashiro`);
  only `kadetka` changes. Ranks are lower case in running prose.

## 4. Core terminology

Keep these forms consistent; inflect them as the sentence requires. The regex targets in `work/config.json` are matched against
lowercase text with accents removed.

### Game and UI

| English | Translation | Notes |
|---|---|---|
| Never Die in Vain | unchanged | title; never translate it |
| settings | Ustawienia |  |
| single player / multiplayer | Jeden gracz / Wielu graczy |  |
| playtesting | Test gry |  |
| developer menu | Menu deweloperskie |  |
| mods | Mody |  |
| credits | Twórcy |  |
| sortie | Wylot | prose `wylot bojowy`; HUD `WYLOT` |
| mission | Misja | distinguish from wylot and operacja |
| operation | Operacja |  |
| mission board | Tablica misji |  |
| briefing / debrief | Odprawa / Omówienie |  |
| wing | Skrzydło | formation/group |
| flight | Klucz | four machines, e.g. `klucz HOTARU`; use `lot` only for literal flying; a keyboard key is `klawisz` |
| wingman / wingmate | Skrzydłowy (fem. Skrzydłowa) |  |
| flight lead | Dowódca klucza (fem. Dowódczyni klucza) | HUD `PROWADZĄCY` |
| squadron / battalion / platoon | Eskadra / Batalion / Pluton |  |
| lobby / hangar / loadout | Lobby / Hangar / Wyposażenie |  |
| TSF model | Model TSF |  |
| pilot / cadet | Pilot (fem. Pilotka) / Kadet (fem. Kadetka) |  |
| simulator | Symulator |  |
| mission complete | Misja wykonana |  |
| signal lost / machine down | Utracono sygnał / Maszyna zniszczona |  |
| objective / kills | Cel / Zniszczone | kills label; prose `zestrzelenia` only for aircraft |
| killed in action | Poległ (fem. Poległa) | gender-neutral label: `Śmierć w walce` |
| causality glitch | Błąd przyczynowości | setting name |

### TSF, BETA and combat

| English | Translation | Notes |
|---|---|---|
| Tactical Surface Fighter (TSF) | unchanged | keep `TSF` (masculine, undeclined); full term only where the source spells it out |
| BETA | BETA | unchanged and undeclined; plural in prose (`BETA atakują`) |
| Soldier-class | Soldier |  |
| Warrior-class | Warrior |  |
| Tank-class | Tank |  |
| Grappler-class | Grappler |  |
| Destroyer-class | Destroyer |  |
| Laser-class | Laser | short HUD form `LASER` |
| Heavy Laser-class | Heavy Laser |  |
| Fort-class | Fort |  |
| caste / herd / horde / swarm / wave | Kasta / Stado / Horda / Rój / Fala |  |
| Hive | unchanged |  |
| jump unit | unchanged |  |
| jump mode | Tryb skoku |  |
| chaff / propellant / heat | Dipole / Paliwo / Ciepło | chaff is not a flare (`flara`) |
| safety / arms | Bezpiecznik / Uzbrojenie | weapon safety |
| SAFE (weapon state on a display) | SAFE | unchanged, `UZBROJENIE: SAFE`; `BEZPIECZNIK` names the switch and is long for the HUD. `ARMED` is `UZBROJONY`. Speech stays Polish |
| terrain assist / formation lock / aim assist | Asysta terenu / Blokada formacji / Wspomaganie celowania |  |
| soft lock / dash | Miękkie namierzanie / Zryw |  |
| assault cannon / 120 mm cannon | Działko szturmowe / Działo 120 mm |  |
| shoulder pintles | Zaczepy naramienne | short HUD form `ZACZEPY` |
| supply pod / resupply | Zasobnik z zaopatrzeniem / Uzupełnienie zapasów |  |
| forward base / firebase / evacuation / convoy | Wysunięta baza / Baza ogniowa / Ewakuacja / Konwój |  |
| hardsuit / fortified suit | Kombinezon pancerny | the same suit, always this name |
| cockpit / sensor | Kokpit / Czujnik |  |
| Eight Minutes of Death / GIDS | Osiem minut śmierci / GIDS | keep `GIDS` |
| AI | SI | never `AI` |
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
- **Number callsigns:** a pilot or ship called by number stays in English: `Dość gadania, Three.` So does
  Kurenai's `fireflies`. Counts (`dwie minuty`) and numbered places, boats and units (`Bateria Trzy`) are translated.
- **Grammar:** one is masculine (`Laser zniszczony`); several take the English plural and a non-masculine-personal
  verb (`Lasers zniszczone`). Add no case endings (`żadnego Laser`).
- **Word order:** these names have no case endings, so put the subject first when a name is the object:
  `Destroyer zmiażdżył Four!`, not `Four zmiażdżył Destroyer!`. `Hive` and `jump unit` are masculine.

### Places, units, operations

Keep the names unchanged; translate only the generic words around them, e.g. `klucz HOTARU`, `skrzydło kapitan Kurenai`, `dowódczyni klucza Kagari`.
Operation names stay exactly as in the source.

## 5. Special cases

- **Internal keys / debug / machine text:** if an entry is plainly a lookup key, code identifier or debug
  overlay, keep the English source unchanged and flag it in the chunk report; the coordinator adds it to a
  skip list. Do not translate it.
- **Acronym-only strings:** leave identical or empty (the game falls back to English). Add them to
  `skip_name_ids` if the validator should treat them as non-player.
- **Placeholders that are English grammar words** (`{their}`, `{her}`, `{them}`, `{HAS}`, `{THEY}`, `{s}`):
  rewrite the sentence naturally without them. Never leave an English pronoun/verb placeholder in a target-language sentence.
- **English plural suffix `%s`** (e.g. `%d sortie%s`): never drop or move the `%s`. A Polish noun cannot take it; prefer a label form before the number, keep the `%s` in place and flag the entry.
- **Shared English strings:** POT msgids are unique and have no `msgctxt`. Pick a translation that works in
  every context listed in `refs`; if two contexts conflict, note it for the coordinator.
- **Puns in card names:** follow section 2 for proper names; adapt card-name puns creatively.
- **Language-specific pitfalls:** never inflect Latin names; no gendered past tense for the unnamed player; `klucz` is a flight and `klawisz` a key; use number-neutral constructions around `%d`.
