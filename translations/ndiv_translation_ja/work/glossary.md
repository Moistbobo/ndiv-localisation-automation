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
| Shiranui | シラヌイ |
| LASERJAGD | レーザーヤークト |
| COFEFE | コフェフェ |
| Croaka-Cola | クローカ・コーラ |

Stays in Latin: model codes (`F-4J`, `F-15J`, `A-10`, `Type-79`), `BETA`, `CP`, `NOE`, `HAF`, `HUD`, `FPS`, `OK`, `AI`,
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
