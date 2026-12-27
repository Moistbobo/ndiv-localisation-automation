# Glossary and style guide — Russian (ru)

Status: **approved for the first translation pass.** These decisions are binding for translators. Keep
the glossary and the matching regex rules in `work/config.json` in sync; `consistency` checks the
rules against the catalogue.

## 1. Language and style

- **Language/script:** modern standard Russian, written in Cyrillic. Use `ё` where it is standard or
  disambiguates meaning (`её`, `всё`, `ещё`, `тяжёлый`); do not substitute accented Latin letters.
- **Register:** direct, military, cinematic. Officers and NCOs use standard military Russian; peers
  and cadets use direct informal address (`ты`) or polite `вы` according to relationship. Swearing
  should sound like real Russian pilot speech, not translated English profanity. Avoid bureaucratic
  calques and English word order.
- **UI voice:** short labels are nominal (one noun or noun phrase, upper case in ALL-CAPS slots);
  instructions are concise imperatives (`Выберите...`, `Откройте...`). Address the player as `вы` in
  system/UI text and in formal radio traffic. Keep labels short enough for the HUD and menus.
- **Gender:** Russian marks gender on past-tense verbs, participles, adjectives and some pronouns, so
  use `work/speaker_map.md` for named characters (Yuma is male; the other women in the speaker map are female; Kuze, Arima,
  Oba, Ogata, Iwasaki and Fujimura are male; generic radio voices are neutral). For the player's
  pilot in playtesting/multiplayer, the pilot has no fixed gender: rewrite to avoid gendered past
  tense, participles and adjectives about the player (use present tense, imperatives, infinitives or
  neutral constructions). In the story Yuma is male. For unknown speakers use neutral wording.
- **Capitals and punctuation:** questions use ASCII `?`. Use Russian «ёлочки» quotation marks, em dash
  `—` in prose, and `…` or `...` for ellipsis. Avoid smart quotes and decorative dashes in short UI
  labels. ALL-CAPS source labels become ALL-CAPS Cyrillic labels; mixed-case sentences use normal
  sentence case. Keep the source's symbols inside formats and placeholders.
- **Numbers and units:** keep numeric placeholders and format specifiers unchanged. Keep short HUD
  unit symbols (`км`, `м`, `мм`, `с`, `%`) short; write units normally in prose. Use a comma as the
  decimal separator in prose only where the source already does.
- **Structure:** preserve exact placeholder order and spelling, newline counts, leading/trailing
  spaces, face tags (`[sad]`, `[happy]`, ...) and decorative Japanese. Rewrite around placeholders
  instead of moving or declining them.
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
| Kitayama, Kashgar, Kamiyama, Osaka, Kyoto, ... | unchanged | places and bases; translate descriptive words around them, e.g. `Передовая база Kitayama` |
| TAKA, HOTARU, SHIDEN, Thunderbolts, FIREFLIES, Hall of Heroes | unchanged | units, nicknames, named places |
| LASERJAGD, THE SEAWALL, REFUGEE EXTRACTION, SEARCH AND DESTROY, BEACHHEAD, THREE GROUPS, THE MINAMIDA LINE | unchanged | operation names |
| Type-77 Gekishin, Type-94 Shiranui, F-4J, F-15J, A-10, Type-79, Type-87, Type-92 | unchanged | model/weapon designations |
| PEEPMASTER, COFEFE, Croaka-Cola, BETA-BASH | unchanged | brands and game titles |
| Countries (Japan, Germany, ...) | normal Russian form, e.g. `Япония`, `Германия` | countries are translated |

- Translate ranks, titles and descriptive words; keep names unchanged and uninflected. Where a title
  normally precedes a name, put the translated title before it (e.g. `капитан Kurenai`).
- Never add Russian case endings to a proper name. If a sentence needs a case, use a preposition or
  restructure so the name stays unchanged; decline only the surrounding common nouns (e.g. `крыло
  капитана Kurenai`).
- Do not transliterate names into Cyrillic; keep the Latin spelling.
- Record any name you had to work around in the chunk report.

## 3. Ranks and forms of address

| English | Translation | Abbreviation / address form |
|---|---|---|
| Cadet | Курсант | Курс. — address a cadet as `курсант` or by surname |
| 2nd Lt. / Second Lieutenant | Младший лейтенант | Мл. лейт. |
| 1st Lt. / First Lieutenant | Старший лейтенант | Ст. лейт. |
| Capt. / Captain | Капитан | Кап. — address as `товарищ капитан` or by rank and surname |
| Maj. / Major | Майор | Майор — address as `товарищ майор` or by rank and surname |
| Lt. Col. / Lieutenant Colonel | Подполковник | Подполк. |
| Col. / Colonel | Полковник | Полк. — address as `товарищ полковник` |
| Maj. Gen. / Major General | Генерал-майор | Ген.-майор — address as `товарищ генерал-майор` |
| Corporal | Капрал | Капр. |

- Subordinates address superiors by rank and surname or `товарищ` + rank; superiors address cadets as
  `курсант` or by surname. Peers use names or callsigns. The `товарищ` + rank form is gender-neutral
  for female and male officers.
- Keep rank abbreviations in narrow HUD slots; do not inflect rank titles when they stand before a
  name in the nominative form.

## 4. Core terminology

Keep these forms consistent. Russian case endings may change to fit the sentence (`вылет` /
`вылета` / `вылете`); use the stem shown in the Notes where a term check
exists.

### Game and UI

| English | Translation | Notes |
|---|---|---|
| Never Die in Vain | unchanged | title |
| settings | Настройки | UI |
| single player / multiplayer | Одиночная игра / Мультиплеер | separate labels |
| playtesting | Плейтест | |
| developer menu | Меню разработчика | |
| mods | Моды | |
| credits | Титры | |
| sortie | Вылет | prose `боевой вылет`; HUD `ВЫЛЕТ`; verb `вылет` |
| mission | Миссия | distinguish from sortie and operation |
| operation | Операция | |
| mission board | Доска миссий | |
| briefing / debrief | Брифинг / Дебрифинг | |
| wing | Крыло | formation/group |
| flight | Звено | e.g. `звено TAKA`; name unchanged |
| wingman / wingmate | Ведомый / товарищ по звену | |
| flight lead | Ведущий звена | |
| lobby / hangar / loadout | Лобби / Ангар / Оснащение | |
| TSF model | Модель ТНИ | |
| pilot / cadet | Пилот / Курсант | |
| simulator | Симулятор | |
| mission complete | Миссия выполнена | |
| signal lost / machine down | Связь потеряна / Машина уничтожена | |
| objective / kills | Цель / Уничтожено | |
| killed in action | Погиб в бою | adjust gender only where a specific female character is named |
| causality glitch | Сбой причинности | setting name |

### TSF, BETA and combat

| English | Translation | Notes |
|---|---|---|
| Tactical Surface Fighter (TSF) | Тактический Наземный Истребитель (ТНИ) | `ТНИ` everywhere, undeclined, masculine; full term only where the source spells it out |
| BETA | BETA | unchanged; indeclinable, avoid gender agreement where possible |
| Soldier-class | Солдат |  |
| Warrior-class | Воин |  |
| Tank-class | Танк |  |
| Grappler-class | Грэпплер | never `Захватчик` |
| Destroyer-class | Разрушитель | never `Эсминец`; `Destroyer charge` is `Рывок Разрушителя`, never `Заряд` |
| Laser-class | Лазер | short HUD form `ЛАЗЕР` |
| Heavy Laser-class | Тяжёлый лазер |  |
| Fort-class | Форт | never `Крепость` |
| caste / herd / horde / swarm / wave | Каста / стадо / орда / рой / волна | |
| Hive | Улей |  |
| jump unit | Прыжковый двигатель | HUD messages and labels in capitals: `ПРЖК. ДВГ`; never `блок` |
| jump mode | Режим прыжка | |
| NOE / HAF / RTB / FARP | NOE / HAF / RTB / FARP | keep the acronyms |
| chaff / propellant / heat | Диполи / Топливо / Нагрев | chaff = countermeasure, not flare |
| safety / arms | Предохранитель / Оружие | safety = weapon safety, the device and the key |
| SAFE (weapon state on a display) | SAFE | unchanged, `ОРУЖИЕ: SAFE`; the Russian word is too long for the HUD. Speech stays `на предохранителе`. `ARMED` is `ВЗВЕДЕНО` |
| terrain assist / formation lock / aim assist | Помощь рельефу / Фиксация строя / Помощь прицеливанию | |
| soft lock / dash | Мягкая фиксация / Рывок | |
| assault cannon / 120 mm cannon | Штурмовая пушка / 120-мм пушка | |
| shoulder pintles | Плечевые крепления | short HUD form may be `КРЕПЛЕНИЯ` |
| supply pod / resupply | Капсула снабжения / Пополнение припасов | |
| forward base / firebase / evacuation / convoy | Передовая база / Огневая база / Эвакуация / Колонна (land), Конвой (naval) | choose convoy wording by context |
| hardsuit / fortified suit | Укреплённый костюм | the same suit; `костюм` for short, never `скафандр` |
| cockpit / sensor | Кабина / Датчик | |
| SIMPLE / ADVANCED (options, labels) | ПРОСТОЙ / ПРОДВИНУТЫЙ | never `РАСШИРЕННО`; `ADVANCED MANOEUVRES` is `ПРОДВИНУТЫЕ МАНЁВРЫ` |
| TSF OS / PEEPMASTER / COFEFE / Croaka-Cola / BETA-BASH | unchanged | brands and titles |
| Eight Minutes of Death / GIDS | Восемь минут смерти / GIDS | translate the term, keep `GIDS` |

### Universe terms

**Decision (user, December 2026, from a Russian speaker's review): these terms are Russian, in the forms in the table
above.** Other languages keep them in English.

- **Never add `-класс`.** `Laser-class` is `Лазер`, `Tank-class` is `Танк`. Write BETA names with a capital in prose:
  `Лазеры видят корабли!`.
- Decline the names and follow the number of the source: `четыре Лазера`, `группа Лазеров`, `Вас раздавил Форт`.
  `Солдат`, `Воин`, `Грэпплер` and `Разрушитель` are animate (`остановите Грэпплеров`); `Лазер`, `Танк` and `Форт`
  are not (`уничтожьте Лазеры`).
- For a HUD count, put the number last: `ЛАЗЕРЫ: %d`.
- `TSF OS` and `TSF-NET` are product names and stay in English.
- **Number callsigns** stay in English: a pilot or ship called by number (`Хватит болтать, Three.`,
  `Two, Three — на дорогу!`) and Kurenai's `fireflies`. Counts (`две минуты`) and numbered places, boats and units
  (`Ангар четыре`, `Вторая батарея`) are translated.

### Places, units, operations

Keep the Latin names unchanged and uninflected; translate only the generic words around them, e.g.
`Передовая база Kitayama`, `звено HOTARU`, `крыло Kurenai`. Operation names stay exactly as in the
source.

## 5. Special cases

- **Internal keys / debug / machine text:** if an entry is plainly a lookup key, code identifier or
  debug overlay, keep the English source unchanged and flag it in the chunk report. Do not translate it.
- **Acronym-only strings:** leave identical or empty (the game falls back to English). Add them to
  `skip_name_ids` only if the validator should treat them as non-player.
- **Placeholders that are English grammar words** (`{their}`, `{her}`, `{them}`, `{HAS}`, `{THEY}`,
  `{s}`): rewrite the sentence naturally without them and report the index for
  `placeholder_exceptions`. Never leave an English pronoun or verb placeholder in a Russian sentence.
- **English plural suffix `%s`** (e.g. `%d sortie%s`): a Russian suffix cannot be appended to an
  English stem; choose a construction that works for both numbers, or keep the Russian word plus `%s`
  and flag it for a possible code-side fix.
- **Shared English strings:** POT msgids are unique and have no `msgctxt`. Pick a translation that works
  in every context listed in `refs`; if two contexts conflict, note it for the coordinator.
- **Puns in card names:** follow section 2 for proper names; adapt card-name puns creatively in Russian
  where the glossary allows it.
- **Versioned files:** the active game file follows `<install_filename>` in `work/config.json`
  (`Русский_<version>.po`). Never rename an existing `.po`; optional archive copies go to
  `releases/<lang>_<version>.po` only.
