# Glossary and style guide — Ukrainian (uk)

Status: **ready for the first translation pass.** These decisions are binding for translators. Keep the glossary and the
matching regex rules in `work/config.json` in sync; `consistency` checks the rules against the catalogue.

## 1. Language and style

- **Language/script:** modern standard Ukrainian (2019 orthography) in Cyrillic, including `ґ`, `є`, `і`, `ї`. Never use Russian
  letters (`ы`, `э`, `ё`, `ъ`), Russian words or calques (`приймати участь`, `на протязі`, `слідуючий`).
- **Register:** direct, military, cinematic. Peers, cadets and family use `ти`; subordinates use `ви` toward superiors. Officers use
  `ти` with their own cadets where the English is personal and `ви` in formal scenes. Swearing keeps the intensity of the English
  with natural Ukrainian words, not Russian ones.
- **UI voice:** short labels are nominal (`Налаштування`, `Ангар`); instructions address the player as `ви` with concise
  imperatives (`Виберіть...`, `Натисніть R`, `Утримуйте...`).
- **Gender:** Ukrainian marks gender in past tense, adjectives and participles. Named characters follow `work/speaker_map.md`; Yuma
  is female in the story. In playtesting and multiplayer the player's pilot has no fixed gender: use present tense, imperatives,
  plural `ви` forms or `-но`/`-то` forms (`Машину втрачено`, `Місію виконано`). Keep unknown speakers neutral in the same way.
- **Capitals and punctuation:** sentence case in labels and titles unless the source is ALL-CAPS. Quotation marks are «...», inner
  ones „...“. Use the spaced em dash ` — ` in prose. ASCII `?` and `!`. The apostrophe is `’` (`зв’язок`, `об’єкт`).
- **Vocative:** use it in address (`пане полковнику`, `курсанте`, `мамо`), but never on Latin-script names.
- **Numerals:** `%d` is followed by different noun forms (1 виліт, 2 вильоти, 5 вильотів). Prefer constructions that work for any
  number, such as `Вильоти: %d`, whenever the placeholder order allows it.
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
| Kitayama, Kashgar, Kamiyama, Osaka, Kyoto, ... | unchanged | places and bases; translate descriptive words around them, e.g. `Передова база Kitayama` |
| TAKA, HOTARU, SHIDEN, Thunderbolts, FIREFLIES, Hall of Heroes | unchanged | units, nicknames, named places |
| LASERJAGD, THE SEAWALL, REFUGEE EXTRACTION, SEARCH AND DESTROY, BEACHHEAD, THREE GROUPS, THE MINAMIDA LINE | unchanged | operation names |
| Type-77 Gekishin, Type-94 Shiranui, F-4J, F-15J, A-10, Type-79, Type-87, Type-92 | unchanged | model/weapon designations |
| PEEPMASTER, COFEFE, Croaka-Cola, BETA-BASH | unchanged | brands and game titles |
| Countries (Japan, Germany, ...) | normal Ukrainian form | e.g. Японія, Німеччина |

- Translate ranks, titles and descriptive words. A translated title goes before the name.
- Do not transliterate names into Cyrillic and never add case endings to them. Put the case on a title or common noun before the
  name (`крило капітана Kurenai`, `наказ полковника Kuze`).
- Record any name you had to work around in the chunk report.

## 3. Ranks and forms of address

| English | Translation | Abbreviation / address form |
|---|---|---|
| Cadet | Курсант (fem. Курсантка) | курс. |
| 2nd Lt. / Second Lieutenant | Молодший лейтенант | мол. л-т |
| 1st Lt. / First Lieutenant | Старший лейтенант | ст. л-т |
| Capt. / Captain | Капітан | к-н |
| Maj. / Major | Майор | м-р |
| Lt. Col. / Lieutenant Colonel | Підполковник | п/п-к |
| Col. / Colonel | Полковник | п-к |
| Maj. Gen. / Major General | Генерал-майор | ген.-м-р — address as `пане генерале` |
| Corporal | Капрал | кпр. |

- Address superiors as `пане` + vocative for men (`пане полковнику`, `пане майоре`) and `пані` + rank for women (`пані капітан`, `пані
  лейтенант`). `Sir`/`Ma'am` follow the same rule. Never use `товариш`. Superiors address cadets by surname or as `курсанте`/`курсантко`.
- Rank words stay masculine for women, with feminine verbs (`капітан Kurenai наказала`); only `курсантка` changes. Ranks are lower
  case in running prose.

## 4. Core terminology

Keep these forms consistent; inflect them as the sentence requires. The regex targets in `work/config.json` are matched against
lowercase text with accents removed.

### Game and UI

| English | Translation | Notes |
|---|---|---|
| Never Die in Vain | unchanged | title; never translate it |
| settings | Налаштування |  |
| single player / multiplayer | Одиночна гра / Мережева гра |  |
| playtesting | Тестування гри |  |
| developer menu | Меню розробника |  |
| mods | Моди |  |
| credits | Автори |  |
| sortie | Виліт | prose `бойовий виліт`; HUD `ВИЛІТ` |
| mission | Місія | distinguish from виліт and операція |
| operation | Операція |  |
| mission board | Дошка місій |  |
| briefing / debrief | Брифінг / Розбір польоту | HUD `РОЗБІР` |
| wing | Крило | formation/group |
| flight | Ланка | four machines, e.g. `ланка HOTARU`; use `політ` only for literal flying |
| wingman / wingmate | Ведений (fem. Ведена) |  |
| flight lead | Ведучий ланки (fem. Ведуча ланки) | HUD `ВЕДУЧИЙ` |
| squadron / battalion / platoon | Ескадрилья / Батальйон / Взвод |  |
| lobby / hangar / loadout | Лобі / Ангар / Спорядження |  |
| TSF model | Модель TSF |  |
| pilot / cadet | Пілот (fem. Пілотка) / Курсант (fem. Курсантка) |  |
| simulator | Симулятор |  |
| mission complete | Місію виконано |  |
| signal lost / machine down | Сигнал втрачено / Машину знищено |  |
| objective / kills | Ціль / Знищено |  |
| killed in action | Загибель у бою | neutral label; `загинув`/`загинула` for a named character |
| causality glitch | Збій причинності | setting name |

### TSF, BETA and combat

| English | Translation | Notes |
|---|---|---|
| Tactical Surface Fighter (TSF) | unchanged | keep `TSF` (masculine, undeclined); full term only where the source spells it out |
| BETA | BETA | unchanged and undeclined, always in Latin letters; plural in prose (`BETA атакують`) |
| Soldier-class | Soldier |  |
| Warrior-class | Warrior |  |
| Tank-class | Tank |  |
| Grappler-class | Grappler |  |
| Destroyer-class | Destroyer |  |
| Laser-class | Laser | short HUD form `LASER` |
| Heavy Laser-class | Heavy Laser |  |
| Fort-class | Fort |  |
| caste / herd / horde / swarm / wave | Каста / Стадо / Орда / Рій / Хвиля |  |
| Hive | unchanged |  |
| jump unit | unchanged |  |
| jump mode | Режим стрибка |  |
| chaff / propellant / heat | Диполі / Паливо / Нагрів | chaff is not a flare (`теплова пастка`) |
| safety / arms | Запобіжник / Озброєння | weapon safety |
| SAFE (weapon state on a display) | SAFE | unchanged, `ОЗБРОЄННЯ: SAFE`; `ЗАПОБІЖНИК` names the switch and is long for the HUD. `ARMED` is `ОЗБРОЄНО`. Speech stays Ukrainian |
| terrain assist / formation lock / aim assist | Допомога з рельєфом / Фіксація строю / Допомога в прицілюванні |  |
| soft lock / dash | М’яке захоплення / Ривок |  |
| assault cannon / 120 mm cannon | Штурмова гармата / 120-мм гармата |  |
| shoulder pintles | Плечові кріплення | short HUD form `КРІПЛЕННЯ` |
| supply pod / resupply | Капсула постачання / Поповнення запасів |  |
| forward base / firebase / evacuation / convoy | Передова база / Вогнева база / Евакуація / Колона (land), Конвой (naval) |  |
| hardsuit / fortified suit | Броньований костюм | the same suit, always this name |
| cockpit / sensor | Кабіна / Датчик |  |
| Eight Minutes of Death / GIDS | Вісім хвилин смерті / GIDS | keep `GIDS` |
| AI | ШІ | never `AI` |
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
- **Number callsigns:** a pilot or ship called by number stays in English: `Досить балачок, Three.` So does
  Kurenai's `fireflies`. Counts (`дві хвилини`) and numbered places, boats and units (`Батарея Три`) are translated.
- **Grammar:** one is masculine (`Laser знищено`, `цей Laser`); several take the English plural and a plural verb
  (`Lasers ведуть вогонь`). Add no case endings.
- **Word order:** these names have no case endings, so put the subject first when a name is the object:
  `Destroyer розчавив Four!`, not `Four розчавив Destroyer!`. For `crushed by a Destroyer-class` write
  `Роздавлено істотою Destroyer`. `Hive` and `jump unit` are masculine.

### Places, units, operations

Keep the names unchanged; translate only the generic words around them, e.g. `ланка HOTARU`, `крило капітана Kurenai`, `ведуча ланки Kagari`.
Operation names stay exactly as in the source.

## 5. Special cases

- **Internal keys / debug / machine text:** if an entry is plainly a lookup key, code identifier or debug
  overlay, keep the English source unchanged and flag it in the chunk report; the coordinator adds it to a
  skip list. Do not translate it.
- **Acronym-only strings:** leave identical or empty (the game falls back to English). Add them to
  `skip_name_ids` if the validator should treat them as non-player.
- **Placeholders that are English grammar words** (`{their}`, `{her}`, `{them}`, `{HAS}`, `{THEY}`, `{s}`):
  rewrite the sentence naturally without them. Never leave an English pronoun/verb placeholder in a target-language sentence.
- **English plural suffix `%s`** (e.g. `%d sortie%s`): never drop or move the `%s`. A Ukrainian noun cannot take it; prefer a label form before the number, keep the `%s` in place and flag the entry.
- **Shared English strings:** POT msgids are unique and have no `msgctxt`. Pick a translation that works in
  every context listed in `refs`; if two contexts conflict, note it for the coordinator.
- **Puns in card names:** follow section 2 for proper names; adapt card-name puns creatively.
- **Language-specific pitfalls:** no Russian words, letters or `товариш`; never inflect or transliterate Latin names; no gendered past tense for the unnamed player; use number-neutral constructions around `%d`.
