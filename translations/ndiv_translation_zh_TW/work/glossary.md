# Traditional Chinese (zh_TW) glossary and style guide — Never Die in Vain 0.7.6

Status: working glossary for this workspace. Treat it as binding for every chunk; flag any proposed change to the
coordinator instead of varying it from chunk to chunk. The matching mechanical rules are in `work/profile.json`
and the regex checks are in `work/config.json`.

## 1. Language and style

- **Language/script:** Traditional Chinese (正體中文), traditional characters only. Use standard Traditional
  Chinese technical vocabulary: 設定, 預設, 載入, 模組, 螢幕, 網路, 資訊, 檔案, 選單, 程式, 支援,
  品質, 影片, 感測器, 訊號, 伺服器, 連線, 帳號, 存檔.
- **Register:** direct, military, cinematic. Dialogue should sound like people speaking under pressure, not
  translated prose. Do not sanitise swearing; use natural Chinese profanity or a sharp retort where the English
  is coarse. Avoid classical/literary Chinese (文言), excessive four-character idioms and English-style long
  attributive chains.
- **UI voice:** short labels are nominal (`設定`, `任務板`, `裝備配置`); instructions and settings descriptions are
  concise imperatives with the subject omitted (`選擇`, `按 1`, `取消出擊`). Do not add `請` unless the English is
  explicitly polite. Use `你` for the player, not `您`.
- **Address:** officers address subordinates by surname/callsign or as `你`; subordinates address superiors by rank
  and name (`Kurenai 上尉`, `Yashiro 中尉`). Names stay in Latin and take no Chinese characters or suffixes. A
  translated rank may precede or follow the name as long as it reads naturally; the established order here is
  `Kurenai 上尉`, `Yashiro 中尉`, `Arima 少將`.
- **Gender:** Chinese does not mark grammatical gender. Use `她`/`他` only when the referent is clear. Yuma is
  female in the story; the other named characters' genders are in section 2. In playtesting and multiplayer the
  player's pilot has no fixed gender: write `你` / `該飛行員` / `對方`, never force a gendered description of the
  player.
- **Capitalisation and punctuation:** Chinese has no letter case. Render English ALL-CAPS UI labels as short,
  natural Chinese labels, not as spaced or shouted characters. Keep Latin acronyms and Latin names in their
  source capitalisation. Use full-width `，。、；：？！` and standard Chinese quotation marks `「」`, `『』`; use `——`
  for a dash and `……` for an ellipsis. Write questions in Chinese with `？`, never ASCII `?` (the validator
  allows ASCII `?` only when the English source itself contains one). Keep ASCII punctuation inside placeholders,
  format strings, URLs and code.
- **Spacing:** do not put spaces between Chinese characters or before full-width punctuation. A single space
  between Chinese and a Latin name or number is acceptable where it helps readability (`Kurenai 上尉`,
  `120 毫米`), but never change the source's **leading or trailing** spaces or runs of spaces used for HUD or
  console alignment.
- **Numbers and units:** keep every numeric placeholder and format specifier exactly. Use Arabic numerals in
  text. In HUD labels keep units short as in the source (`m`, `km/h`, `mm`); in running prose use Chinese units
  (`公尺`, `公里`, `毫米`, `公里/小時`). Do not change decimal/thousands formatting inside format strings.
- **Structure:** preserve the exact number of real newlines, all leading/trailing spaces, all placeholders in the
  same order, and leading face tags (`[sad]`, `[happy]`, `[serious]`, ...) in English. Preserve decorative
  Japanese exactly; translate only the English part.
- **Japanese text in the source:** many strings contain decorative Japanese titles or bilingual lines
  (`Japanese\nEnglish`). Keep the Japanese line exactly where it is and translate only the English line, keeping
  the same number of newlines. Do not replace source Japanese with Chinese.

## 2. Proper names and callsigns

**Default rule: all proper names, callsigns, places, units, operations, model designations and brands stay in
Latin exactly as in the English source.** Ranks, titles and descriptive words around them are translated.
Countries take normal Traditional Chinese names. Do not transliterate names into Chinese characters.

| English | In translation | Gender | Notes |
|---|---|---|---|
| Yuma Kirishima | Yuma Kirishima | male | story protagonist, cadet, HOTARU-4 |
| Kagari | Kagari | female | flight lead |
| Tsukikage | Tsukikage | female | quiet, fatalistic |
| Hayabusa | Hayabusa | female | loud, nervy |
| Kurenai | Kurenai | female | captain, wing commander |
| Shirasagi | Shirasagi | female | formal, politely merciless |
| Kogarashi | Kogarashi | female | loud, cheerful about machines |
| Ibuki | Ibuki | female | warm, always hungry |
| Shigure | Shigure | female | shy, brilliant, apologetic |
| Yashiro | Yashiro | female | 1st Lt., instructor |
| Ayane Tachibana | Ayane Tachibana | female | 1st Lt., HOTARU-1 |
| Kaede Morishita | Kaede Morishita | female | HOTARU-2 |
| Shun Ogata | Shun Ogata | male | HOTARU-3 |
| Rin Kurosawa | Rin Kurosawa | female | HOTARU-5 |
| Haruto Iwasaki | Haruto Iwasaki | male | HOTARU-6 |
| Daichi Fujimura | Daichi Fujimura | male | HOTARU-7 |
| Hinata Asakura | Hinata Asakura | female | HOTARU-8 |
| Seiichiro Kuze | Seiichiro Kuze | male | Colonel |
| Oba | Oba | male | Major |
| Arima | Arima | male | Major General |
| Kitayama, Kashgar, Kamiyama, Minamida, Hagane | unchanged | — | places, bases and firebase names |
| Kyushu, Kumamoto, Akita, Sendai, Osaka, Shimane, Kyoto, Sakaigawa | unchanged | — | place names |
| TAKA, HOTARU, SHIDEN, Thunderbolts, FIREFLIES | unchanged | — | units and nicknames |
| Hall of Heroes | Hall of Heroes | — | named place; keep Latin |
| LASERJAGD, THE SEAWALL, REFUGEE EXTRACTION, SEARCH AND DESTROY, BEACHHEAD, THREE GROUPS, THE MINAMIDA LINE | unchanged | — | operation names |
| Type-77 Gekishin, Type-94 Shiranui, Type-89 Kagerou, F-4J, F-15J, A-10, Type-79, Type-87, Type-92 | unchanged | — | model and weapon designations |
| PEEPMASTER, COFEFE, Croaka-Cola, BETA-BASH | unchanged | — | brands and game titles |

Examples of the name rule in running text:

- `Captain Kurenai's wing` → `Kurenai 上尉的編隊`
- `Lt. Yashiro's morning class` → `Yashiro 中尉的早課`
- `Taka Flight` → `Taka 小隊`; `Hotaru Flight` → `Hotaru 小隊`; `Shiden Flight` → `Shiden 小隊`
- `Kitayama Forward Base` → `Kitayama 前線基地`
- `Firebase Hagane` → `Hagane 火力基地`
- `Operation LASERJAGD` → `LASERJAGD 作戰` (or `作戰：LASERJAGD` for the label)
- `Japan / Japanese` → `日本` / `日本的`; `Germany` → `德國`; `United States` → `美國`
- `the Hive` is a common BETA term (`巢穴`), not a proper name, unless it is clearly part of an untranslated
  operation label.

## 3. Ranks and forms of address

| English | Traditional Chinese | Abbreviation / address |
|---|---|---|
| Cadet | 學員 | address by surname/callsign, e.g. `Kirishima` |
| 2nd Lt. / Second Lieutenant | 少尉 | `少尉` after the name in prose: `X 少尉` |
| 1st Lt. / First Lieutenant | 中尉 | `中尉` after the name: `Yashiro 中尉` |
| Capt. / Captain | 上尉 | `上尉` after the name: `Kurenai 上尉` |
| Maj. / Major | 少校 | `少校` after the name: `Oba 少校` |
| Lt. Col. / Lieutenant Colonel | 中校 | `中校` after the name |
| Col. / Colonel | 上校 | `上校` after the name: `Kuze 上校` |
| Maj. Gen. / Major General | 少將 | `少將` after the name: `Arima 少將` |
| Corporal | 下士 | `下士` after the name |

`Lieutenant` in dialogue is `中尉` for 1st Lt. Yashiro/Tachibana and `少尉` for a second lieutenant; use the
character's actual rank. Keep the Latin surname untouched: `Yashiro 中尉`, not a Chinese rendering of the name.
There is no special polite pronoun for superiors; military directness applies to `你`.

## 4. Core terminology

Keep this table in sync with `terms` and `keep_latin` in `work/config.json`. Where a regex in the config lists
additional alternatives, the glossary form is the preferred one.

### Game and UI

| English | Traditional Chinese | Notes |
|---|---|---|
| Never Die in Vain | unchanged | title |
| settings | 設定 | |
| single player / multiplayer | 單人遊戲 / 多人遊戲 | |
| playtesting | 試玩 | `PLAYTESTING` menu → `試玩` |
| developer menu | 開發者選單 | |
| mods / mod | 模組 | `MODS` menu → `模組` |
| credits (staff) | 製作人員 | not the currency |
| COMMISSARY CREDITS | 福利社點數 | in-game currency; distinguish from `CREDITS` |
| sortie | 出擊 | `SORTIE` → `出擊`; `sortie` as a countable mission |
| mission | 任務 | distinct from sortie/operation |
| operation | 作戰 | e.g. `OPERATION: LASERJAGD` → `作戰：LASERJAGD` |
| mission board | 任務板 | |
| briefing / debrief | 作戰簡報 / 作戰講評 | `TACTICAL BRIEFING` → `戰術簡報` |
| wing | 編隊 | Kurenai's wing = `Kurenai 上尉的編隊` |
| flight | 小隊 | `Taka Flight` → `Taka 小隊`; `FLIGHT 2` → `第2小隊` |
| wingman / wingmate | 僚機 | |
| flight lead | 小隊長 | |
| wing leader | 編隊長 | |
| lobby | 大廳 | |
| hangar | 機庫 | |
| loadout | 裝備配置 | |
| TSF model | TSF 型號 | |
| pilot / cadet | 飛行員 / 學員 | |
| simulator | 模擬器 | |
| mission complete | 任務完成 | |
| signal lost | 訊號中斷 | HUD short form |
| machine down | 機體損毀 | HUD short form |
| objective / kills | 目標 / 擊破數 | |
| killed in action (KIA) | 陣亡 | |
| causality glitch | 因果律異常 | setting name |

### TSF, BETA and combat

| English | Traditional Chinese | Notes |
|---|---|---|
| Tactical Surface Fighter (TSF) | 戰術機（TSF） | usually keep `TSF` |
| BETA | BETA | keep Latin; no plural suffix |
| Soldier-class | 士兵級 | HUD short: `士兵級` |
| Warrior-class | 鬥士級 | |
| Tank-class | 戰車級 | |
| Grappler-class | 要擊級 | the big forearms |
| Destroyer-class | 突擊級 | the armoured charger |
| Laser-class | 光線級 | HUD short: `光線級` |
| Heavy Laser-class | 重光線級 | |
| Fort-class | 要塞級 | |
| caste | 種類 | BETA kind/caste |
| herd / horde / swarm / wave | 獸群 / 大群 / 蟲群 / 波次 | wave also has non-BETA senses; do not apply mechanically |
| Hive | 巢穴 | BETA hive |
| jump unit | 跳躍單元 | |
| jump mode | 跳躍模式 | |
| NOE / HAF / RTB / FARP | NOE / HAF / RTB / FARP | keep acronyms |
| chaff | 干擾箔 | countermeasure; not a flare |
| propellant | 推進劑 | |
| heat | 熱量 | HUD may shorten to `熱量` |
| safety / arms | 保險 / 武裝 | `SAFE` = 保險中; `ARM WEAPONS` = 解除武器保險 / 武器待發 |
| terrain assist | 地形輔助 | HUD short: `地形輔助` |
| formation lock | 編隊鎖定 | |
| aim assist | 瞄準輔助 | |
| soft lock | 軟鎖定 | sword soft lock |
| dash | 衝刺 | |
| assault cannon | 突擊砲 | Type-87 assault cannon |
| 120 mm cannon | 120 毫米砲 | |
| shoulder pintles | 肩部掛架 | HUD short: `肩部掛架` |
| supply pod / resupply | 補給艙 / 補給 | resupply the action can be `補給` |
| forward base | 前線基地 | |
| firebase | 火力基地 | |
| evacuation | 撤離 | civilians/vehicles; not `疏散` unless the context is purely civilian crowd control |
| convoy | 車隊 | road convoys of trucks/buses, not a naval convoy |
| hardsuit | 強化服 | |
| cockpit | 座艙 | |
| sensor | 感測器 | |
| TSF OS / PEEPMASTER / COFEFE / Croaka-Cola / BETA-BASH | unchanged | brands and titles |
| Eight Minutes of Death | 死亡八分鐘 | setting/term |
| GIDS | GIDS | keep acronym; full term `G元素誘導解離症候群` |

### Places, units and operations

Keep operation names, unit names, callsigns, place names and model names in Latin; translate only the
surrounding descriptive words (`前線基地`, `小隊`, `作戰`, `火力基地`).

| English | Traditional Chinese |
|---|---|
| Japan / Japanese | 日本 / 日本的 |
| Imperial Japanese Army / Imperial forces | 日本帝國陸軍 / 帝國軍 |
| United Nations (UN) | 聯合國（UN） |
| Kitayama Forward Base | Kitayama 前線基地 |
| Kitayama valley | Kitayama 山谷 |
| Kamiyama depot | Kamiyama 倉庫 |
| Taka Flight / Hotaru Flight / Shiden Flight | Taka 小隊 / Hotaru 小隊 / Shiden 小隊 |
| Thunderbolts / FIREFLIES | unchanged |
| LASERJAGD / REFUGEE EXTRACTION / SEARCH AND DESTROY / THE SEAWALL / BEACHHEAD / THREE GROUPS / THE MINAMIDA LINE | unchanged |
| Type-77 Gekishin / Type-94 Shiranui / Type-89 Kagerou / F-4J / F-15J / A-10 | unchanged |
| Hall of Heroes | Hall of Heroes |

## 5. Special cases

- **Internal keys, debug and machine text:** if an entry is plainly a lookup key, code identifier, debug overlay,
  bug/crash report, protocol string or shader source, keep the English source unchanged and flag it in the
  report. Do not invent a Chinese translation for code that must match.
- **Acronym-only strings:** `NOE`, `HAF`, `RTB`, `FARP`, `BETA`, `TSF`, `HUD`, `FPS`, `OK`, `AI`, `TSF OS` stay
  as in the source.
- **AI chat system prompts:** left English by design (the pipeline marks them `ai_prompt` and exports them empty).
  Do not translate them in a chunk.
- **English grammar placeholders:** the source contains English grammar words inside braces, such as `{her}`,
  `{them}`, `{their}`, `{Their}`, `{HAS}`, `{THEY}`, `{s}` (indices 649, 10596, 10774, 10775, 10780, 10783, 10864,
  10869, 10873, 10874 and others). Chinese does not need these English grammar words. Rewrite the sentence
  naturally without them, keep the real placeholders (`{name}`, `{n}`, `%s`, ...) in order, and report the index
  so the coordinator can add it to `placeholder_exceptions` in `work/config.json`. Never leave an English
  pronoun or verb form inside a Chinese sentence.
- **English plural/verb suffix `%s`:** strings such as `%d more sortie%s`, `%d model%s`, `%d TARGET%s HIT`,
  `GROUP%s`, `WIN%s` use `%s` only to add an English plural or verb ending. Chinese has no such suffix: rewrite
  the line without that suffix placeholder, keep the other placeholders in order, and report the index for
  `placeholder_exceptions`. Do not append a Chinese character to a Latin stem through `%s`.
- **Faces and markup:** leading `[sad]`, `[happy]`, `[serious]`, `[shy]`, `[neutral]` tags are engine keys: keep
  them in English at the very start. Keep `[E]`, `[MMB]`, `[%s]`, `<...>` and all `%` format specifiers intact.
- **Shared English strings:** POT msgids are unique and have no `msgctxt`. Pick a phrasing that works in every
  context listed in `refs`; if two contexts conflict, note it for the coordinator.
- **Puns and card names:** `BETA-BASH` card names and attack names are short, punchy and funny; adapt puns into
  natural Traditional Chinese where possible, but keep `BETA-BASH` in Latin. Rules text stays precise.
- **HUD and tight UI:** Chinese glyphs are wider than Latin letters. HUD labels should be as short as the meaning
  allows (often 2–6 characters); do not pad them to match English length. Settings descriptions stay complete
  and natural. Check `long UI translation` warnings and shorten genuine HUD/label cases.
- **Versioned files:** the active game file follows the requester's versioned naming:
  `<game>/user-dropbox/????_v<version>.po` (this release: `????_v1.0.1.po`). Never rename it to
  `zh_TW.po` and never touch any other existing `.po`. Optional archive copies belong in
  `releases/zh_TW_v<version>.po`.

## 6. Voice notes

- Kagari: calm, decisive; short sentences.
- Tsukikage: quiet, low, slightly fatalistic; do not make her poetic.
- Hayabusa: loud, mouthy, nervy; contractions and slang are natural in Chinese (`行吧`, `搞什麼`, `別鬧了`).
- Kurenai: stern with dry humour; she can cut a cadet down in one line.
- Shirasagi: formal, courteous on the surface and merciless underneath; polished wording, not ornate classical
  Chinese.
- Kogarashi: loud and cheerful about machines; she can talk fast and enthusiastically.
- Ibuki: warm, a little anxious, always thinking about food.
- Shigure: shy, brilliant, apologetic; hesitation without making her incoherent.
- Yashiro: precise instructor; clean, clipped military Chinese.
- Cadets in the story are rookies under fire: fear, adrenaline and bravado should be audible.
