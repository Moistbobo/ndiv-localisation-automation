# Japanese (ja) glossary and style guide — Never Die in Vain 0.7.6

Status: working glossary for this workspace. Treat it as binding for every chunk; flag any proposed change to the
coordinator instead of varying it from chunk to chunk. The matching mechanical rules are in `work/profile.json`
and the regex checks are in `work/config.json`.

## 1. Language and style

- **Language/script:** Modern Standard Japanese, kanji and kana. No spaces between Japanese characters. Use the
  game's existing Japanese terminology where the source already supplies it (`第2小隊`, `作戦説明`, `光線級`,
  `編隊`, `出撃`, `候補生`, ...).
- **Register:** direct, military, cinematic. UI labels and instructions are concise and usually omit the subject;
  narration and lore are plain `だ・である` style; dialogue follows the speaker. Do not over-polite every line:
  superiors to subordinates can use plain or gentle `です・ます`; subordinates to superiors normally use
  `です・ます`; peers and cadets speak casually. Kurenai can be blunt and dry; Shirasagi is formal and politely
  merciless. Do not sanitise swearing; use a natural Japanese equivalent or a sharp retort.
- **UI voice:** short labels are nominal (`設定`, `任務板`, `装備構成`); instructions and settings descriptions
  are short imperatives or noun phrases (`選択`, `1 を押す`, `出撃を中止`). Use `～する` / `～してください` only
  when the English is explicitly polite or instructional; do not stuff UI text with `お願いします`.
- **Address:** use rank + Latin name, with the rank after the name: `Kurenai 大尉`, `Yashiro 中尉`,
  `Arima 少将`, `Kuze 大佐`. Cadets are addressed by surname or callsign (`Kirishima`, `Hotaru-4`). Do not add
  `さん`/`ちゃん`/`君` unless the English or the established character voice demands it. `Captain Kurenai's wing`
  → `Kurenai 大尉の編隊`.
- **Gender:** Japanese usually omits the subject, so use omission first. Yuma is female in the story; do not give
  her a masculine first-person pronoun (`俺`/`僕`). Do not force feminine sentence-final particles (`わ`,
  `かしら`) on every female speaker; let each character's voice decide. In playtesting and multiplayer the
  player's pilot has no fixed gender: omit the subject or use neutral wording (`パイロット`, `自分`), and avoid
  `俺`/`僕`/`あたし` and gendered descriptions of the player. Named characters' genders are in section 2.
- **Capitalisation and punctuation:** Japanese has no letter case. Render English ALL-CAPS labels as short,
  natural Japanese labels; keep Latin acronyms and Latin names in their source capitalisation. Use full-width
  `、。！？` and Japanese quotation marks `「」`, `『』`; use `……` for an ellipsis and `——` for a dash. Write
  questions in Japanese with `？`, never ASCII `?` (the validator allows ASCII `?` only when the English source
  itself contains one). Keep ASCII punctuation inside placeholders, format strings, URLs and code.
- **Spacing:** do not put spaces between Japanese characters. A single space between Japanese and a Latin name
  or number is acceptable where it helps readability (`Kurenai 大尉`, `120 ミリ`), but never change the source's
  **leading or trailing** spaces or runs of spaces used for HUD or console alignment.
- **Numbers and units:** keep every numeric placeholder and format specifier exactly. Use Arabic numerals in
  text. In HUD labels keep units short as in the source (`m`, `km/h`, `mm`); in running prose use Japanese units
  (`メートル`, `キロメートル`, `ミリ`, `時速…キロ`). Do not change decimal/thousands formatting inside format
  strings.
- **Structure:** preserve the exact number of real newlines, all leading/trailing spaces, all placeholders in the
  same order, and leading face tags (`[sad]`, `[happy]`, `[serious]`, ...) in English. Preserve source Japanese
  characters and decorative Japanese text.
- **Existing Japanese in the source:** the English POT already contains some Japanese (`FLIGHT 2  /  第2小隊`,
  `TACTICAL BRIEFING  作戦説明`, `光線級`, `HOTARU FLIGHT   ホタル小隊`, bilingual story subtitles). This is not
  foreign decoration to replace: keep it. For a fixed bilingual UI label whose Japanese half is already the
  correct term, you may use the Japanese half alone (`FLIGHT 2  /  第2小隊` → `第2小隊`) unless the English half
  carries information the Japanese lacks. For bilingual story lines (`Japanese\nEnglish`), keep the Japanese
  line unchanged and translate the English line; preserve the newline count.

## 2. Proper names and callsigns

**Default rule: all proper names, callsigns, places, units, operations, model designations and brands stay in
Latin exactly as in the English source.** Ranks, titles and descriptive words around them are translated.
Countries take normal Japanese names. Do not convert names into kanji or katakana: no `霧島`, `夕麻`, `カガリ`,
`紅`, etc. for characters, places or units.

| English | In translation | Gender | Notes |
|---|---|---|---|
| Yuma Kirishima | Yuma Kirishima | female | story protagonist, cadet, HOTARU-4 |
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

- `Captain Kurenai's wing` → `Kurenai 大尉の編隊`
- `Lt. Yashiro's morning class` → `Yashiro 中尉の朝の授業`
- `Taka Flight` → `Taka 小隊`; `Hotaru Flight` → `Hotaru 小隊`; `Shiden Flight` → `Shiden 小隊`
- `Kitayama Forward Base` → `Kitayama 前線基地`
- `Firebase Hagane` → `Hagane 火力基地`
- `Operation LASERJAGD` → `作戦：LASERJAGD` (or `LASERJAGD 作戦`)
- `Japan / Japanese` → `日本` / `日本の`; `Germany` → `ドイツ`; `United States` → `アメリカ`
- `the Hive` is a common BETA term (`巣`), not a proper name, unless it is clearly part of an untranslated
  operation label.

## 3. Ranks and forms of address

| English | Japanese | Abbreviation / address |
|---|---|---|
| Cadet | 候補生 | address by surname/callsign, e.g. `Kirishima` |
| 2nd Lt. / Second Lieutenant | 少尉 | `X 少尉` |
| 1st Lt. / First Lieutenant | 中尉 | `Yashiro 中尉` |
| Capt. / Captain | 大尉 | `Kurenai 大尉` |
| Maj. / Major | 少佐 | `Oba 少佐` |
| Lt. Col. / Lieutenant Colonel | 中佐 | `X 中佐` |
| Col. / Colonel | 大佐 | `Kuze 大佐` |
| Maj. Gen. / Major General | 少将 | `Arima 少将` |
| Corporal | 伍長 | `X 伍長` |

`Lieutenant` in dialogue is `中尉` for 1st Lt. Yashiro/Tachibana and `少尉` for a second lieutenant; use the
character's actual rank. Keep the Latin surname untouched. Japanese honorifics (`さん`, `ちゃん`, `君`) are not
added by default; rank+surname is the military default.

## 4. Core terminology

Keep this table in sync with `terms` and `keep_latin` in `work/config.json`. Where a regex in the config lists
additional alternatives, the glossary form is the preferred one.

### Game and UI

| English | Japanese | Notes |
|---|---|---|
| Never Die in Vain | unchanged | title |
| settings | 設定 | |
| single player / multiplayer | シングルプレイ / マルチプレイ | |
| playtesting | プレイテスト | `PLAYTESTING` menu → `プレイテスト` |
| developer menu | 開発者メニュー | |
| mods / mod | MOD | `MODS` menu → `MOD` |
| credits (staff) | クレジット | not the currency |
| COMMISSARY CREDITS | 購買部クレジット | in-game currency; distinguish from `CREDITS` |
| sortie | 出撃 | `SORTIE` → `出撃` |
| mission | 任務 | distinct from sortie/operation |
| operation | 作戦 | `OPERATION: LASERJAGD` → `作戦：LASERJAGD` |
| mission board | 作戦板 | matches the source's own Japanese |
| briefing / debrief | 作戦説明 / 作戦講評 | `TACTICAL BRIEFING` → `作戦説明` |
| wing | 編隊 | Kurenai's wing = `Kurenai 大尉の編隊` |
| flight | 小隊 | `Taka Flight` → `Taka 小隊`; `FLIGHT 2` → `第2小隊` |
| wingman / wingmate | 僚機 | |
| flight lead | 小隊長 | |
| wing leader | 編隊長 | |
| lobby | ロビー | |
| hangar | ハンガー | |
| loadout | 装備構成 | |
| TSF model | TSF 型式 | |
| pilot / cadet | パイロット / 候補生 | |
| simulator | シミュレーター | |
| mission complete | 任務完了 | |
| signal lost | 通信途絶 | HUD short form |
| machine down | 機体喪失 | HUD short form |
| objective / kills | 目標 / 撃破数 | |
| killed in action (KIA) | 戦死 | |
| causality glitch | 因果律異常 | setting name |

### TSF, BETA and combat

| English | Japanese | Notes |
|---|---|---|
| Tactical Surface Fighter (TSF) | 戦術機（TSF） | usually keep `TSF` |
| BETA | BETA | keep Latin; no plural suffix; count with `体` etc. where needed |
| Soldier-class | 兵士級 | HUD short: `兵士級` |
| Warrior-class | 戦士級 | |
| Tank-class | 戦車級 | |
| Grappler-class | 突撃級 | |
| Destroyer-class | 要撃級 | |
| Laser-class | 光線級 | HUD short: `光線級` |
| Heavy Laser-class | 重光線級 | |
| Fort-class | 要塞級 | |
| caste | 種類 | BETA kind/caste |
| herd / horde / swarm / wave | 群れ / 大群 / スウォーム / 波状攻撃 | `WAVE %d` label can be `第%d波`; wave also has non-BETA senses |
| Hive | 巣 | BETA hive |
| jump unit | 跳躍ユニット | |
| jump mode | 跳躍モード | |
| NOE / HAF / RTB / FARP | NOE / HAF / RTB / FARP | keep acronyms |
| chaff | チャフ | countermeasure; not a flare |
| propellant | 推進剤 | |
| heat | 熱量 | HUD may shorten to `熱` |
| safety / arms | 安全装置 / 武装 | `SAFE` = 安全装置 ON; `ARM WEAPONS` = 武器を武装 / 発射可能にする |
| terrain assist | 地形アシスト | HUD short: `地形アシスト` |
| formation lock | 編隊ロック | |
| aim assist | エイムアシスト | |
| soft lock | ソフトロック | sword soft lock |
| dash | ダッシュ | |
| assault cannon | 突撃砲 | Type-87 assault cannon |
| 120 mm cannon | 120mm砲 | |
| shoulder pintles | 肩部ピントル | HUD short: `肩部ピントル` |
| supply pod / resupply | 補給ポッド / 再補給 | resupply as a noun can be `補給` |
| forward base | 前線基地 | |
| firebase | 火力基地 | |
| evacuation | 避難 | civilians/vehicles |
| convoy | 輸送隊 | road convoys of trucks/buses, not a naval convoy |
| hardsuit | ハードスーツ | |
| cockpit | コックピット | |
| sensor | センサー | |
| TSF OS / PEEPMASTER / COFEFE / Croaka-Cola / BETA-BASH | unchanged | brands and titles |
| Eight Minutes of Death | 死の八分間 | setting/term |
| GIDS | GIDS | keep acronym; full term `G元素誘発解離症候群` |

### Places, units and operations

Keep operation names, unit names, callsigns, place names and model names in Latin; translate only the
surrounding descriptive words (`前線基地`, `小隊`, `作戦`, `火力基地`).

| English | Japanese |
|---|---|
| Japan / Japanese | 日本 / 日本の |
| Imperial Japanese Army / Imperial forces | 帝国陸軍 / 帝国軍 |
| United Nations (UN) | 国連（UN） |
| Kitayama Forward Base | Kitayama 前線基地 |
| Kitayama valley | Kitayama 渓谷 |
| Kamiyama depot | Kamiyama 補給所 |
| Taka Flight / Hotaru Flight / Shiden Flight | Taka 小隊 / Hotaru 小隊 / Shiden 小隊 |
| Thunderbolts / FIREFLIES | unchanged |
| LASERJAGD / REFUGEE EXTRACTION / SEARCH AND DESTROY / THE SEAWALL / BEACHHEAD / THREE GROUPS / THE MINAMIDA LINE | unchanged |
| Type-77 Gekishin / Type-94 Shiranui / Type-89 Kagerou / F-4J / F-15J / A-10 | unchanged |
| Hall of Heroes | Hall of Heroes |

## 5. Special cases

- **Internal keys, debug and machine text:** if an entry is plainly a lookup key, code identifier, debug overlay,
  bug/crash report, protocol string or shader source, keep the English source unchanged and flag it in the
  report. Do not invent a Japanese translation for code that must match.
- **Acronym-only strings:** `NOE`, `HAF`, `RTB`, `FARP`, `BETA`, `TSF`, `HUD`, `FPS`, `OK`, `AI`, `TSF OS` stay
  as in the source.
- **AI chat system prompts:** left English by design (the pipeline marks them `ai_prompt` and exports them empty).
  Do not translate them in a chunk.
- **English grammar placeholders:** the source contains English grammar words inside braces, such as `{her}`,
  `{them}`, `{their}`, `{Their}`, `{HAS}`, `{THEY}`, `{s}` (indices 649, 10596, 10774, 10775, 10780, 10783, 10864,
  10869, 10873, 10874 and others). Japanese does not need these English grammar words. Rewrite the sentence
  naturally without them, keep the real placeholders (`{name}`, `{n}`, `%s`, ...) in order, and report the index
  so the coordinator can add it to `placeholder_exceptions` in `work/config.json`. Never leave an English
  pronoun or verb form inside a Japanese sentence.
- **English plural/verb suffix `%s`:** strings such as `%d more sortie%s`, `%d model%s`, `%d TARGET%s HIT`,
  `GROUP%s`, `WIN%s` use `%s` only to add an English plural or verb ending. Japanese has no such suffix: rewrite
  the line without that suffix placeholder, keep the other placeholders in order, and report the index for
  `placeholder_exceptions`. Do not append a Japanese character to a Latin stem through `%s`.
- **Faces and markup:** leading `[sad]`, `[happy]`, `[serious]`, `[shy]`, `[neutral]` tags are engine keys: keep
  them in English at the very start. Keep `[E]`, `[MMB]`, `[%s]`, `<...>` and all `%` format specifiers intact.
- **Shared English strings:** POT msgids are unique and have no `msgctxt`. Pick a phrasing that works in every
  context listed in `refs`; if two contexts conflict, note it for the coordinator.
- **Puns and card names:** `BETA-BASH` card names and attack names are short, punchy and funny; adapt puns into
  natural Japanese where possible, but keep `BETA-BASH` in Latin. Rules text stays precise.
- **HUD and tight UI:** Japanese labels can be short but katakana loanwords take space. Prefer concise kanji/kana
  forms where the meaning is clear, and check `long UI translation` warnings. Settings descriptions stay complete
  and natural.
- **Versioned files:** the active game file follows the requester's versioned naming:
  `<game>/user-dropbox/???_v<version>.po` (this release: `???_v1.0.1.po`). Never rename it to
  `ja.po` and never touch any other existing `.po`. Optional archive copies belong in
  `releases/ja_v<version>.po`.

## 6. Voice notes

- Kagari: calm, decisive; short sentences, little wasted motion.
- Tsukikage: quiet, low, slightly fatalistic; do not make her poetic.
- Hayabusa: loud, mouthy, nervy; casual and slangy, can run her mouth.
- Kurenai: stern with dry humour; she can cut a cadet down in one line.
- Shirasagi: formal, courteous on the surface and merciless underneath; polished `です・ます`, never flustered.
- Kogarashi: loud and cheerful about machines; fast, enthusiastic, affectionate about her TSF.
- Ibuki: warm, a little anxious, always thinking about food.
- Shigure: shy, brilliant, apologetic; hesitation without making her incoherent.
- Yashiro: precise instructor; clean, clipped military Japanese.
- Cadets in the story are rookies under fire: fear, adrenaline and bravado should be audible.
