# Japanese (ja) glossary and style guide — Never Die in Vain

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
- **UI address:** do not translate "your" as `あなたの`; drop it or use `自分の`. Use `：` and `！` after Japanese text.
- **UI voice:** short labels are nominal (`設定`, `任務板`, `装備構成`); instructions and settings descriptions
  are short imperatives or noun phrases (`選択`, `1 を押す`, `出撃を中止`). Use `～する` / `～してください` only
  when the English is explicitly polite or instructional; do not stuff UI text with `お願いします`.
- **Address:** put the rank after the name, with no space: `紅大尉`, `屋代中尉`,
  `有馬少将`, `久世大佐`. Cadets are addressed by surname or callsign (`霧島`, `ホタル4`). Do not add
  `さん`/`ちゃん`/`君` unless the English or the established character voice demands it. `Captain Kurenai's wing`
  → `紅大尉の編隊`.
- **Gender:** Japanese usually omits the subject, so use omission first. Yuma is male in the story and speaks of himself as `俺`. Do not force feminine sentence-final particles (`わ`,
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

## 2. The game's own Japanese, names and callsigns

**Many entries carry `Japanese in the game: …` in their `comment`. That is the line the Japanese game itself shows or
speaks. It is authoritative: use it, including its wording, names and terms.** Only adapt what a subtitle needs:
keep the source's face tag, placeholders, newlines and leading/trailing spaces, and write key names and clock times
as text (`Y キー`, `13:50`), not as spoken (`ワイキー`, `一三五〇`).

**Names are written in Japanese**, as the game writes them. Do not leave character, unit or place names in Latin.

| English | Japanese | Gender | Notes |
|---|---|---|---|
| Yuma | 悠真 | male | story protagonist, cadet, HOTARU-4 |
| Kirishima | 霧島 | male | protagonist's surname |
| Takeru | タケル | male | older brother; Yuma calls him 兄貴/兄さん |
| Kagari | 篝 | female | flight lead |
| Tsukikage | 月影 | female |  |
| Hayabusa | 隼 | female |  |
| Kurenai | 紅 | female | captain |
| Shirasagi | 白鷺 | female |  |
| Kogarashi | 小枯 | female |  |
| Ibuki | 伊吹 | female |  |
| Shigure | 時雨 | female |  |
| Yashiro | 屋代 | female | instructor |
| Tachibana | 立花 | female | 1st Lt. |
| Ayane | 綾音 | female |  |
| Morishita | 森下 | female |  |
| Kaede | 楓 | female |  |
| Ogata | 緒方 | male |  |
| Shun | シュン | male | full name 緒方駿 |
| Kurosawa | 黒沢 | female |  |
| Rin | 凛 | female |  |
| Iwasaki | 岩崎 | male |  |
| Haruto | 陽翔 | male |  |
| Fujimura | 藤村 | male |  |
| Daichi | 大地 | male |  |
| Asakura | 朝倉 | female |  |
| Hinata | ひなた | female |  |
| Kuze | 久世 | male | Colonel |
| Oba | 大庭 | male | Major |
| Arima | 有馬 | male | Major General |

Places:

| English | Japanese |
|---|---|
| Kitayama | 北山 |
| Kashgar | カシュガル |
| Kamiyama | 上山 |
| Minamida | 南田 |
| Hagane | 鋼 |
| Kunihara | 国原 |
| Okumura | 奥村 |
| Minose | 箕瀬 |
| Sakaigawa | 境川 |
| Kyushu | 九州 |
| Kumamoto | 熊本 |
| Akita | 秋田 |
| Sendai | 仙台 |
| Kyoto | 京都 |

Units, operations and brands the game writes in Japanese:

| English | Japanese |
|---|---|
| Taka | タカ |
| Hotaru | ホタル / 蛍 |
| Shiden | シデン |
| Thunderbolts | サンダーボルト |
| FIREFLIES | 蛍 |
| Shiranui | 不知火 |
| Gekishin | 撃震 |
| Zuikaku | 瑞鶴 |
| Kagerou | 陽炎 |
| Fubuki | 吹雪 |
| Takemikazuchi | 武御雷 |
| LASERJAGD | レーザーヤークト |
| COFEFE | コフェフェ |
| Croaka-Cola | クローカ・コーラ |

Stays in Latin: US model codes (`F-4J`, `F-15J`, `A-10`), `BETA`, `CP`, `NOE`, `HAF`, `HUD`, `FPS`, `OK`, `AI`,
`TSF OS`, `PEEPMASTER`, `BETA-BASH` and the title `Never Die in Vain`.

Callsign numbers follow the game: `Two` → `二番`, `Three` → `三番`, `Flight two` → `第二小隊`, `Hotaru-4` → `ホタル4`.

## 3. Ranks and forms of address

| English | Japanese | Abbreviation / address |
|---|---|---|
| Cadet | 候補生 | address by surname/callsign, e.g. `霧島` |
| 2nd Lt. / Second Lieutenant | 少尉 | `X少尉` |
| 1st Lt. / First Lieutenant | 中尉 | `屋代中尉` |
| Capt. / Captain | 大尉 | `紅大尉` |
| Maj. / Major | 少佐 | `大庭少佐` |
| Lt. Col. / Lieutenant Colonel | 中佐 | `X中佐` |
| Col. / Colonel | 大佐 | `久世大佐` |
| Maj. Gen. / Major General | 少将 | `有馬少将` |
| Corporal | 伍長 | `X伍長` |

`Lieutenant` in dialogue is `中尉` for 1st Lt. Yashiro/Tachibana and `少尉` for a second lieutenant; use the
character's actual rank.  Japanese honorifics (`さん`, `ちゃん`, `君`) are not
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
| TSF model | 戦術機の型式 | |
| pilot / cadet | 衛士 / 候補生 | `衛士` for a TSF pilot; `パイロット` only for other aircraft |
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
| Tactical Surface Fighter (TSF) | 戦術機 | `TSF` → `戦術機` everywhere except `TSF OS`; `What does TSF stand for?` may keep `TSF` |
| BETA | BETA | keep Latin; no plural suffix; count with `体` etc. where needed |
| Soldier-class | 兵士級 | HUD short: `兵士級` |
| Warrior-class | 闘士級 | |
| Tank-class | 戦車級 | |
| Grappler-class | 要撃級 | the big forearms |
| Destroyer-class | 突撃級 | the armoured charger |
| Laser-class | 光線級 | UI and HUD; spoken lines follow the game (often `レーザー級`) |
| Heavy Laser-class | 重光線級 | |
| Fort-class | 要塞級 | |
| caste | 種類 | BETA kind/caste |
| herd / horde / swarm / wave | 群れ / 大群 / スウォーム / 波状攻撃 | `WAVE %d` label can be `第%d波`; wave also has non-BETA senses |
| Hive | ハイヴ | BETA hive |
| jump unit | 跳躍ユニット | |
| jump mode | 跳躍モード | |
| NOE / HAF / RTB / FARP | NOE / HAF / 帰投 / 前進補給点 | |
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

## 4a. TSF and BETA reference

Source of each form: **G** = the game's own Japanese; **S** = Muv-Luv series usage found in fan references (not
checked against official material); **P** = proposed here (translator knowledge), change if the game or an official
source says otherwise. **G** wins over **S**, and **S** over **P**.

### TSF models

Write Japanese TSF type designations with `式` and Arabic numerals (`94式不知火`, `77式撃震`, bare `94式`), never
`TYPE-94` or `Type-77`. US/Soviet model codes stay in Latin (`F-4J`, `F-15J`). Use the kanji name in running text
and labels; never romaji or katakana for Japanese machines. Preserve extra internal spaces in aligned HUD labels.

| English | Japanese | Source | Notes |
|---|---|---|---|
| Type-77 Gekishin / F-4J | 77式撃震 | S | Japanese F-4 |
| Type-82 Zuikaku | 82式瑞鶴 | S | Royal Guard machine developed from 77式撃震 |
| Type-89 Kagerou / F-15J | 89式陽炎 | S | Japanese F-15 |
| Type-94 Shiranui | 94式不知火 | S | Type-2 variant: 94式不知火・弐型 |
| Type-97 Fubuki | 97式吹雪 | S | advanced trainer |
| Type-00 Takemikazuchi | 00式武御雷 | S | Royal Guard |
| A-6J Wadatsumi | 海神 | G | amphibious; the US base model stays `A-6` |
| F-4 Phantom | F-4 ファントム | S | |
| F-15 Eagle | F-15 イーグル | S | |
| F-16 Fighting Falcon | F-16 ファイティング・ファルコン | P | |
| F-22A Raptor | F-22A ラプター | S | |
| A-10 Thunderbolt II | A-10 サンダーボルトII | P | |
| A-12 Avenger | A-12 アベンジャー | P | |
| Tactical Surface Fighter | 戦術歩行戦闘機 (short: 戦術機) | S | long form only where the English spells it out |
| Mitsuhishi / Fugaku / Kawazaki | 光菱 / 富嶽 / 河崎 | P | makers |

Text on screen always uses the kanji name, including the bare labels (`translate_names` in `work/config.json` lets them be
translated). Voice-line hints may stay in katakana.

**Exception to the game's Japanese:** the game writes Shiranui as `シラヌイ`; this translation writes `不知火`. A line taken from the game has to be recorded in `work/fix_requests.json`, or the next run puts `シラヌイ` back.

### Weapons, equipment and positions

| English | Japanese | Source | Notes |
|---|---|---|---|
| Type 87 (assault cannon) | 87式突撃砲 | G / S | speech: `87式` |
| Type 87 Support | 87式支援突撃砲 | S | |
| Type-79 sword | 79式長刀 | G | a TSF `sword` is 長刀 in labels and lore; the game's own dialogue also says 剣, so keep its wording in **G** lines. 剣聖 and 剣士 stay |
| Type-65 knife | 65式短刀 | S | `knife` in speech: ナイフ (G) |
| Type-92 shield | 92式の盾 / 92式多目的追加装甲 | G / S | HUD short: 盾 or シールド |
| pylon | パイロン | G | |
| jump unit | 跳躍ユニット | G | |
| propellant | 推進剤 | G | |
| GUN SWEEPER | ガン・スイーパー | G | |
| STORM VANGUARD | ストーム・バンガード | G | |
| HEAVY SWEEPER | ヘヴィ・スイーパー | G | |

The game writes some type numbers with kanji numerals in speech (`九二式`, `七九式`, `八七式`). In a line with
**G** Japanese, follow the line; elsewhere use Arabic numerals.

### BETA classes

| English | Japanese | Source | What it is |
|---|---|---|---|
| Soldier-class | 兵士級 | S | small, hunts people |
| Warrior-class | 闘士級 | P | small |
| Tank-class | 戦車級 | G / S | small, swarms and bites through armour |
| Grappler-class | 要撃級 | G / S | heavy forearms |
| Destroyer-class | 突撃級 | G / S | charger with frontal armour shell |
| Laser-class | 光線級 (speech: レーザー級) | G / S | |
| Heavy Laser-class | 重光線級 | G / S | |
| Fort-class / Fortress-class | 要塞級 | G / S | largest common kind |
| Carrier-class | 母艦級 | P | |
| Brain-class (superior) | 頭脳級 / 重頭脳級 | S | 重頭脳級 is the one in the Original Hive |
| Reactor-class | 反応炉級 | P | the game's wording; the series calls the core 反応炉 |

Class names take no `BETA` suffix or plural; count with `体`.

### Hives and related terms

| English | Japanese | Source |
|---|---|---|
| Hive | ハイヴ | G / S |
| Original Hive | オリジナルハイヴ | S |
| Monument | モニュメント | S |
| gate / drift mouth | 門 | G |
| drift (horizontal tunnel) | 横坑 | S |
| shaft / main shaft | 縦坑 / 主縦坑 | S |
| hall / main hall | 広間 / 大広間 | S |
| reactor | 反応炉 | S |
| G-Element | G元素 | S |
| G-Bomb | G弾 | P |
| laser ceiling | 照射限界 | G |

## 5. Special cases

- **Internal keys, debug and machine text:** if an entry is plainly a lookup key, code identifier, debug overlay,
  bug/crash report, protocol string or shader source, keep the English source unchanged and flag it in the
  report. Do not invent a Japanese translation for code that must match.
- **Acronym-only strings:** `NOE`, `HAF`, `BETA`, `HUD`, `FPS`, `OK`, `AI`, `TSF OS` stay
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
  `GROUP%s`, `WIN%s` use `%s` only to add an English plural or verb ending. The `%s` must still be kept: the game
  shows the English line when a `%` specifier is missing. Keep the English word it belongs to and put `%s` straight
  after it (`REMOVE THE LAST ROAD (%d ROAD%s)` → `最後の道路を削除（%d ROAD%s）`). Never put it after a Japanese word.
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
