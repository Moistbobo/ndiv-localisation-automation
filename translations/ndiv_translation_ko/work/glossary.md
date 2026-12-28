# Glossary and style guide — Korean (ko)

Status: **approved for the first translation pass.** These decisions are binding for translators. Keep
the glossary and the matching regex rules in `work/config.json` in sync; `consistency` checks the
rules against the catalogue.

## 1. Language and style

- **Language/script:** Modern standard Korean (South Korea, 표준어) in Hangul. Use standard Korean
  orthography and spacing (띄어쓰기). Use natural Korean military/science-fiction vocabulary and loanwords
  under the standard Korean loanword orthography (외래어 표기법), e.g. `콕핏`, `채프`, `시뮬레이터`.
- **Register:** direct, military, cinematic Korean. Officers speak plainly and formally; cadets and peers
  speak naturally without caricature. Match the English intensity; do not sanitise swearing — use natural
  Korean profanity of the same strength where the English is coarse. Use speech levels to show hierarchy:
  subordinates to superiors use `하십시오체`/polite forms (`대위님`, `중위님`); superiors to cadets may use
  `하게체`/`해라체`; peers use `반말` or polite speech as fits the relationship and the speaker's voice.
  Narration and formal text use `합니다체`/`평서형`.
- **UI voice:** short labels are concise noun phrases (`설정`, `격납고`, `출격`, `임무`). Instructions are
  concise polite imperatives (`선택하십시오`, `누르십시오`) or neutral declaratives. Address the player
  politely (`당신` is avoided in Korean; omit the subject or use `플레이어`/`조종사` contextually). Keep
  labels short enough for menus and the HUD.
- **Gender:** Korean has no grammatical gender and rarely uses pronouns. Never use gendered pronouns or
  agreement; refer to characters by name, callsign or title. Use `work/speaker_map.md` for who is speaking
  and their voice. In the story the player is Yuma (male), but the Korean text should not add gender
  marking anyway. In playtesting and multiplayer the player's pilot has no fixed gender: keep all wording
  neutral. For unknown speakers use neutral constructions.
- **Capitals and punctuation:** questions and exclamations use ASCII `?` and `!`. Korean has no letter case:
  render ALL-CAPS English labels as natural Korean noun phrases in Hangul; keep Latin acronyms and brand
  names in uppercase Latin (`BETA`, `TSF`, `NOE`). Use standard Korean punctuation: comma, period, colon,
  parentheses, double quotes `“...”` in prose, `...` or `…` for ellipses matching the source. Keep source
  symbols inside formats and placeholders.
- **Numbers and units:** keep numeric placeholders and format specifiers unchanged. In prose use commas
  for thousands (`1,500`) and normal Korean decimal style; never edit a number inside a format specifier.
  Keep short HUD unit symbols (`km`, `m`, `mm`, `s`, `%`) as in the source; write units normally in prose
  (`120mm 포`, `킬로미터`).
- **Structure:** preserve exact placeholder order and spelling, newline counts, leading/trailing spaces,
  face tags (`[sad]`, `[happy]`, ...) and decorative Japanese. Rewrite around placeholders instead of
  moving them. Korean particles after a Latin name attach directly to the name (`Kurenai가`, `Yuma의`,
  `BETA를`); a translated title follows the name with a space (`Kurenai 대위`).
- **Japanese:** keep decorative Japanese titles and the Japanese line of bilingual subtitles; translate
  only the English component.

## 2. Proper names and callsigns

**Decision: proper names, callsigns, units, operations, places, models and brands stay exactly as in the
English source (Latin script) and are not translated or transliterated into Hangul.**

| English | In translation | Notes |
|---|---|---|
| Yuma Kirishima | Yuma Kirishima | protagonist, male, HOTARU-4 |
| Kagari, Tsukikage, Hayabusa, Kurenai, Shirasagi, Kogarashi, Ibuki, Shigure, Yashiro | unchanged | characters |
| Tachibana, Morishita, Ogata, Kurosawa, Iwasaki, Fujimura, Asakura, Kuze, Oba, Arima | unchanged | characters |
| Kitayama, Kashgar, Kamiyama, Osaka, Kyoto, ... | unchanged | places and bases; translate descriptive words around them, e.g. `Kitayama 전방 기지` |
| TAKA, HOTARU, SHIDEN, Thunderbolts, FIREFLIES, Hall of Heroes | unchanged | units and named places; `Hotaru 편대` keeps `Hotaru` |
| LASERJAGD, THE SEAWALL, REFUGEE EXTRACTION, SEARCH AND DESTROY, BEACHHEAD, THREE GROUPS, THE MINAMIDA LINE | unchanged | operation names |
| Type-77 Gekishin, Type-94 Shiranui, F-4J, F-15J, A-10, Type-79, Type-87, Type-92 | unchanged | model/weapon designations |
| PEEPMASTER, COFEFE, Croaka-Cola, BETA-BASH | unchanged | brands and game titles |
| Countries (Japan, Germany, ...) | normal Korean form, e.g. `일본`, `독일` | countries are translated |

- Translate ranks, titles and descriptive words; keep Latin names unchanged. A translated title normally
  follows the Latin name (`Kurenai 대위`, `Yashiro 중위`, `Tachibana 중위`, `Arima 소장`). Attach Korean
  particles directly to the Latin name without a space (`Kurenai가`, `Yuma의`, `Hotaru 편대`).
- Do not transliterate names into Hangul (`쿠레나이`, `유마` are wrong). Record any name you had to work
  around in the chunk report.
- Kurenai's nickname for her pilots, `fireflies` (`FIREFLIES`), refers to Hotaru Flight: translate the
  common noun as `반딧불이`/`반딧불이들` where it is used as a nickname or title, but keep `Hotaru` in
  callsigns (`Hotaru-4`, `Hotaru 편대`).

## 3. Ranks and forms of address

| English | Translation | Abbreviation / address form |
|---|---|---|
| Cadet | 생도 | 생도 — address as `생도` or by name |
| 2nd Lt. / Second Lieutenant | 소위 | 소위 — address as `소위님` or by rank + name |
| 1st Lt. / First Lieutenant | 중위 | 중위 — address as `중위님` |
| Capt. / Captain | 대위 | 대위 — address as `대위님` |
| Maj. / Major | 소령 | 소령 — address as `소령님` |
| Lt. Col. / Lieutenant Colonel | 중령 | 중령 — address as `중령님` |
| Col. / Colonel | 대령 | 대령 — address as `대령님` |
| Maj. Gen. / Major General | 소장 | 소장 — address as `소장님` |
| Corporal | 상병 | 상병 |

- Titles follow the Latin name with a space (`Kurenai 대위`, `Yashiro 중위`, `Kuze 대령`, `Arima 소장`).
  In direct address, rank + `님` is natural (`대위님`, `중위님`, `소장님`); rank alone or rank + name is
  also acceptable. Superiors address cadets as `생도` or by name; peers use first names, callsigns or
  nicknames with the speech level their relationship allows.
- Korean ranks are gender-neutral; do not add feminine forms. Keep rank abbreviations short in narrow HUD
  slots (`소위`, `중위`, `대위`, `소령`, `중령`, `대령`, `소장`, `상병`).

## 4. Core terminology

Keep these forms consistent. Korean has no grammatical gender or plural suffix; particles follow normal
Korean grammar. The regex targets in `work/config.json` are matched against lowercased text, so Korean
forms are matched directly.

### Game and UI

| English | Translation | Notes |
|---|---|---|
| Never Die in Vain | unchanged | title; never translate the game title |
| settings | 설정 | UI |
| single player / multiplayer | 싱글 플레이 / 멀티플레이 | separate labels |
| playtesting | 플레이테스트 | |
| developer menu | 개발자 메뉴 | |
| mods | 모드 | |
| credits | 크레딧 | |
| sortie | 출격 | verb form `출격하다`; HUD `출격` |
| mission | 임무 | distinguish from sortie and operation |
| operation | 작전 | |
| mission board | 임무 게시판 | |
| briefing / debrief | 브리핑 / 디브리핑 | UI labels |
| wing | 편대 | the game's own `WING / 編隊` label and `A WING = 4 TSFs` make a wing one 편대: e.g. `Kurenai 대위의 편대` |
| flight | 편대 | e.g. `Hotaru 편대`; `FLIGHT 2` → `2번 편대`; name stays Latin |
| wingman / wingmate | 윙맨 / 편대원 | |
| flight lead | 편대장 | HUD `편대장` |
| lobby / hangar / loadout | 로비 / 격납고 / 무장 구성 | short HUD form `무장` |
| TSF model | 전술기 모델 | |
| pilot / cadet | 조종사 / 생도 | |
| simulator | 시뮬레이터 | |
| mission complete | 임무 완료 | |
| signal lost / machine down | 신호 상실 / 기체 격추 | HUD status labels |
| objective / kills | 목표 / 격추 수 | kills = `격추 수`, HUD `격추` |
| killed in action | 전사 | status label; HUD `KIA` may stay `KIA` |
| causality glitch | 인과율 오류 | setting name |

### TSF, BETA and combat

| English | Translation | Notes |
|---|---|---|
| Tactical Surface Fighter (TSF) | 전술기 (TSF) | translate the full term as `전술기`; `TSF` acronym may remain, especially in UI/model strings |
| BETA | BETA | unchanged; attach Korean particles (`BETA가`, `BETA를`); no plural suffix |
| Soldier-class | 병사급 | HUD `병사` |
| Warrior-class | 투사급 | HUD `투사` |
| Tank-class | 전차급 | HUD `전차`; ordinary tanks are `탱크` |
| Grappler-class | 요격급 | HUD `요격` |
| Destroyer-class | 돌격급 | HUD `돌격` |
| Laser-class | 광선급 | HUD `광선`; laser beams/warnings are ordinary `레이저` |
| Heavy Laser-class | 중광선급 | HUD `중광선` |
| Fort-class | 요새급 | HUD `요새` |
| Reactor-class | 반응로급 | HUD `반응로` |
| caste / herd / horde / swarm / wave | 종류 / 무리 / 대군 / 군집 / 웨이브 | BETA `종류`, `무리`, `군집`, `웨이브` |
| Hive | 하이브 | |
| jump unit | 점프 유닛 | |
| jump mode | 점프 모드 | |
| NOE / HAF / RTB / FARP | NOE / HAF / RTB / FARP | keep the acronyms |
| chaff / propellant / heat | 채프 / 추진제 / 열 | chaff = countermeasure, not flare |
| safety / arms | 안전장치 / 무장 | safety = weapon safety |
| terrain assist / formation lock / aim assist | 지형 보조 / 편대 고정 / 조준 보조 | |
| soft lock / dash | 소프트 록 / 대시 | |
| assault cannon / 120 mm cannon | 돌격포 / 120mm 포 | |
| shoulder pintles | 어깨 핀틀 | short HUD form `핀틀`; pintle (gun mount) = `핀틀`, distinct from pylon = `파일런` |
| pylon | 파일런 | weapon hardpoint; distinct from pintle = `핀틀` |
| supply pod / resupply | 보급 포드 / 재보급 | |
| forward base / firebase / evacuation / convoy | 전방 기지 / 화력 기지 / 대피 / 수송대 (road), 선단 (naval) | choose convoy wording by context |
| hardsuit / cockpit / sensor | 강화복 / 조종석 / 센서 | |
| TSF OS / PEEPMASTER / COFEFE / Croaka-Cola / BETA-BASH | unchanged | brands and titles |
| Eight Minutes of Death / GIDS | 죽음의 8분 / GIDS | translate the term, keep `GIDS` |
| AI | AI | keep `AI`, not `인공지능` |

### Universe terms: Korean Muv-Luv terminology

**Decision (user, December 2026): use established Korean Muv-Luv terminology for BETA classes and TSF
terms; character, place, unit and operation names stay in Latin as in the English source.**

- **BETA class names** take the established Korean Muv-Luv forms with `-급`: `병사급` (Soldier), `투사급`
  (Warrior), `전차급` (Tank), `요격급` (Grappler), `돌격급` (Destroyer), `광선급` (Laser), `중광선급`
  (Heavy Laser), `요새급` (Fort), `반응로급` (Reactor). In short HUD labels use the stem (`병사`, `광선`,
  `요새`, ...). Do not use English-derived forms such as `솔저급`, `탱크급`, `그래플러급`, `레이저급` or
  `리액터급` for the BETA classes; ordinary tanks and laser beams are still `탱크` and `레이저`.
- This includes a bare name that means the BETA (`a Destroyer` → `돌격급`, `Grapplers` → `요격급`).
  Ordinary tanks, fuel tanks, human soldiers, laser beams, laser warnings and the laser ceiling are
  translated normally (`탱크`, `병사`, `레이저`).
- **TSF terms:** `Tactical Surface Fighter` / `TSF` → `전술기`; `Hive` → `하이브`; `jump unit` →
  `점프 유닛`. `BETA` itself stays `BETA`, uninflected except for Korean particles.
- **Wing/flight:** both `wing` and `flight` render as `편대` in Korean (`Kurenai 대위의 편대`, `Hotaru 편대`),
  because the game's own Japanese labels `WING` as 編隊 and a wing is one 4-TSF 편대. Do not use `비행단`
  (a much larger air-force wing) for the game's wing.
- **Callsigns and numbered units:** callsigns, including pilots or ships called by number (`Three`),
  stay in English as in the source. Counts (`two minutes`) and numbered places, boats and units
  (`Hangar Four`, `Battery Two`) are translated (`4번 격납고`, `2번 포대`).
- **Particles:** attach Korean particles directly to the name (`광선급이`, `BETA가`, `Hotaru 편대의`).

### Places, units, operations

Keep the names unchanged; translate only the generic words around them, e.g. `Kitayama 전방 기지`,
`Hotaru 편대`, `Kurenai 대위의 편대`, `편대장 Kagari`. Operation names stay exactly as in the source.

## 5. Special cases

- **Internal keys / debug / machine text:** if an entry is plainly a lookup key, code identifier or
  debug overlay, keep the English source unchanged and flag it in the chunk report. Do not translate it.
- **Acronym-only strings:** leave identical or empty (the game falls back to English). Add them to
  `skip_name_ids` only if the validator should treat them as non-player. `CP`, `HUD`, `FPS`, `OK`, `KIA`
  stay as in the source; `AI` stays `AI`.
- **Placeholders that are English grammar words** (`{their}`, `{her}`, `{them}`, `{HAS}`, `{THEY}`, `{s}`):
  rewrite the sentence naturally without them. Never leave an English pronoun or verb placeholder in a
  Korean sentence.
- **English plural suffix `%s`** (e.g. `%d sortie%s`): Korean nouns do not inflect for plural, so keep the
  Korean noun plus `%s` (`%d 출격%s`) and flag the entry for a possible code-side fix; never drop or move
  the `%s`.
- **Shared English strings:** POT msgids are unique and have no `msgctxt`. Pick a translation that works
  in every context listed in `refs`; if two contexts conflict, note it for the coordinator.
- **Puns in card names:** follow section 2 for proper names; adapt card-name puns creatively in Korean
  where the glossary allows it.
- **Language-specific pitfalls:** do not transliterate Latin names into Hangul; do not add gendered
  pronouns; keep `AI` as `AI`; use the established Korean Muv-Luv class names (`광선급`, `요격급`, `돌격급`,
  `반응로급`, ...) rather than English-derived forms (`레이저급`, `리액터급`); translate `wing`/`flight` as
  `편대` (not `비행단`); keep `pintle` = `핀틀` distinct from `pylon` = `파일런`; attach particles directly
  to Latin names; use appropriate Korean speech levels for rank relationships; ALL-CAPS labels become
  natural Korean noun phrases.
- **Versioned files:** the active game file follows `<install_filename>` in `work/config.json`
  (`한국어_<version>.po`). Never rename an existing `.po`; optional archive copies go to
  `releases/<lang>_<version>.po` only.
