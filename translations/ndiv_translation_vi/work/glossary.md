# Vietnamese (vi) glossary and style guide — Never Die in Vain 0.7.12

Status: **binding for every chunk** in this workspace. Flag any proposed change to the coordinator instead of
varying terminology from chunk to chunk. The regex checks below match `work/config.json`.

## 1. Language and style

- **Language/script:** Modern Standard Vietnamese (tiếng Việt), Latin script with full diacritics (quốc ngữ).
  Use standard Hanoi-based spelling and normal Vietnamese words; avoid Chinese/Japanese characters except where
  the English source itself contains Japanese text to preserve.
- **Register:** direct, military, cinematic, natural spoken Vietnamese. UI labels and instructions are short,
  plain and impersonal/imperative; narration and lore are clear prose; dialogue follows the speaker. Do not
  translate word-for-word from English: write what a Vietnamese pilot would actually say.
- **UI voice:** short labels are noun phrases or imperative verbs (`CÀI ĐẶT`, `BẢNG NHIỆM VỤ`, `BẮT ĐẦU`,
  `QUAY LẠI`). Address the player as **bạn** in UI hints, tutorials, settings descriptions and generic
  playtesting/multiplayer text. Avoid gendered words for the player's pilot in playtesting/multiplayer.
- **ALL-CAPS labels:** write Vietnamese labels in ALL CAPS **with full diacritics** (`XUẤT KÍCH`, `CÀI ĐẶT`,
  `MỤC TIÊU`, `ĐẠI ÚY`). Vietnamese does not drop accents in capitals.
- **Punctuation:** use normal Vietnamese/Latin punctuation: ASCII `?`, `!`, `.`, `,`, `:`, `;`, parentheses, and
  `"..."` or `“...”` for quotes. Keep `—` / `-` as in the source when natural. Ellipsis `...` is fine. There is
  no special Vietnamese question mark; ASCII `?` is correct.
- **Gender and pronouns:** Vietnamese has no grammatical gender agreement, but pronouns carry gender/age/status.
  - UI/playtesting/multiplayer: `bạn` for the player, `tôi`/omitted subject for the speaker; never assign a
    gender or family role to the player's pilot.
  - Story: Yuma Kirishima is female (cadet, Hotaru-4). She narrates first-person as `tôi` or drops the subject.
    Superiors address her as `học viên Kirishima`, `Kirishima`, `cô`, or `em` according to voice; she addresses
    superiors by rank (`Đại úy`, `Trung úy`, `Thiếu tá`, ...), with `tôi` or politely omitted subject. Male
    characters are referred to as `anh`/`ông`/rank; female characters as `cô`/`chị`/rank. Peers/cadets use
    `cậu`–`tớ` or `mình`–`bạn`; do not make every conversation stiff.
  - Narration/lore: third person, formal, `ông`/`bà`/`cô`/`họ` or names/ranks; encyclopedic and neutral.
  - Keep pronoun choices consistent within a conversation and with the character's voice in section 6.
- **Swearing:** do not sanitise. Use natural, level-appropriate Vietnamese exclamations (`chết tiệt`, `khốn
  kiếp`, `quái vật`, `trời ơi`, ...), stronger only where the English is strong. Keep it speakable.
- **Names:** all proper names, callsigns, places, bases, units, operation names, model designations and brands
  stay in **Latin exactly as in the English source** (see section 2). Ranks/titles and descriptive words are
  translated. Countries use normal Vietnamese names (`Nhật Bản`, `Đức`, `Mỹ`, ...).
- **Japanese text in the source:** keep decorative Japanese and the Japanese line of bilingual labels/subtitles
  where they occur; translate the English component. Never drop Japanese characters the source contains.
- **Structure:** preserve exact newline counts, leading/trailing spaces (including aligned HUD/console runs),
  placeholders in the same order, and leading face tags (`[sad]`, `[happy]`, `[serious]`, ...) in English.
- **Numbers and units:** keep numeric placeholders/format specifiers exactly. HUD units stay short (`m`, `km/h`,
  `mm`, `s`); prose may use `mét`, `ki-lô-mét`, `mm`. Do not change decimal/thousands formatting inside format
  strings.
- **UI length:** Vietnamese is often longer than English. Keep HUD labels short (2–5 words) and avoid long
  explanatory labels where the English is a compact button/caption; settings descriptions may be complete.

## 2. Proper names and callsigns

**Rule: all proper names stay exactly as in the English source (Latin script); do not transliterate or
Sino-Vietnamese-ise them.**

| English | In translation | Notes |
|---|---|---|
| Yuma Kirishima | Yuma Kirishima | protagonist, female, cadet, HOTARU-4 |
| Kagari, Tsukikage, Hayabusa, Kurenai, Shirasagi, Kogarashi, Ibuki, Shigure, Yashiro | unchanged | characters |
| Tachibana, Morishita, Ogata, Kurosawa, Iwasaki, Fujimura, Asakura, Kuze, Oba, Arima | unchanged | characters |
| Kitayama, Kashgar, Kamiyama, Minamida, Hagane, Osaka, Kyoto, Kyushu, ... | unchanged | places/bases; translate descriptive words around them |
| TAKA, HOTARU, SHIDEN, Thunderbolts, FIREFLIES, Hall of Heroes | unchanged | units, nicknames, places |
| LASERJAGD, THE SEAWALL, REFUGEE EXTRACTION, SEARCH AND DESTROY, BEACHHEAD, THREE GROUPS, THE MINAMIDA LINE | unchanged | operation names |
| Type-77 Gekishin, Type-94 Shiranui, Type-89 Kagerou, F-4J, F-15J, A-10, Type-79, Type-87, Type-92 | unchanged | models/weapons |
| PEEPMASTER, COFEFE, Croaka-Cola, BETA-BASH | unchanged | brands/titles |
| Japan / Japanese | Nhật Bản / người Nhật (or "của Nhật") | countries use normal Vietnamese names |
| Germany / United States / United Nations | Đức / Mỹ / Liên Hợp Quốc | |

Examples:
- `Captain Kurenai's wing` → `phi đoàn của Đại úy Kurenai`
- `Lt. Yashiro's morning class` → `lớp học buổi sáng của Trung úy Yashiro`
- `Taka Flight` → `Phi đội Taka`; `Hotaru Flight` → `Phi đội Hotaru`
- `Kitayama Forward Base` → `Căn cứ tiền phương Kitayama`
- `Firebase Hagane` → `Hỏa điểm Hagane`
- `Operation LASERJAGD` → `Chiến dịch LASERJAGD`
- `the Hive` (BETA term) → `Tổ` (common noun, translated), unless part of an untranslated proper label.

## 3. Ranks and forms of address

| English | Vietnamese | Abbreviation / address |
|---|---|---|
| Cadet | Học viên | `học viên Kirishima`, `Kirishima`, `cô`, `em` |
| 2nd Lt. / Second Lieutenant | Thiếu úy | `Thiếu úy` |
| 1st Lt. / First Lieutenant | Trung úy | `Trung úy Yashiro` |
| Capt. / Captain | Đại úy | `Đại úy Kurenai` |
| Maj. / Major | Thiếu tá | `Thiếu tá Oba` |
| Lt. Col. / Lieutenant Colonel | Trung tá | `Trung tá` |
| Col. / Colonel | Đại tá | `Đại tá Kuze` |
| Maj. Gen. / Major General | Thiếu tướng | `Thiếu tướng Arima` |
| Corporal | Hạ sĩ | `Hạ sĩ` |

- `CAPT.` → `ĐẠI ÚY`; `COL.` → `ĐẠI TÁ` in ALL-CAPS contexts.
- A subordinate addressing a superior uses rank (optionally `thưa ...`) and `tôi`/omitted subject; superiors
  addressing cadets use surname/callsign or `học viên`, with `cô`/`em` where natural for a female cadet.
  Keep it military, not overly familiar unless the English is.
- `Lieutenant` in dialogue means the character's actual rank: Yashiro/Tachibana are `Trung úy`; a second
  lieutenant is `Thiếu úy`.

## 4. Core terminology

Keep this table in sync with `terms` / `keep_latin` in `work/config.json`. Where a regex lists alternatives,
the glossary form is preferred.

### Game and UI

| English | Vietnamese | Notes |
|---|---|---|
| Never Die in Vain | unchanged | title |
| settings | cài đặt | |
| single player / multiplayer | chơi đơn / chơi nhiều người | short labels: `ĐƠN` / `NHIỀU NGƯỜI` |
| playtesting | thử nghiệm | menu/category |
| developer menu | menu nhà phát triển | |
| mods / mod | mod | loanword kept; `MODS` menu → `MOD` |
| credits (staff) | đội ngũ thực hiện / ghi công | not the currency |
| COMMISSARY CREDITS | Tín dụng Quân nhu | in-game currency |
| sortie | xuất kích | noun/verb; `SORTIE` → `XUẤT KÍCH` |
| mission | nhiệm vụ | distinguish from sortie/operation |
| operation | chiến dịch | `OPERATION: LASERJAGD` → `CHIẾN DỊCH: LASERJAGD` |
| mission board | bảng nhiệm vụ | |
| briefing / debrief | tóm tắt nhiệm vụ / tổng kết nhiệm vụ | `TACTICAL BRIEFING` → `TÓM TẮT CHIẾN THUẬT` |
| wing | phi đoàn | Kurenai's wing = `phi đoàn của Đại úy Kurenai` |
| flight | phi đội | `Taka Flight` → `Phi đội Taka`; `FLIGHT 2` → `PHI ĐỘI 2` |
| wingman / wingmate | đồng đội yểm hộ / phi công yểm hộ | |
| flight lead | trưởng phi đội | |
| wing leader | trưởng phi đoàn | |
| lobby | sảnh chờ | |
| hangar | nhà chứa máy bay | can shorten to `nhà chứa` in tight HUD |
| loadout | cấu hình vũ khí / trang bị | short HUD: `TRANG BỊ` |
| TSF model | mẫu TSF | |
| pilot / cadet | phi công / học viên | |
| simulator | máy mô phỏng / buồng mô phỏng | |
| mission complete | hoàn thành nhiệm vụ | |
| signal lost | mất tín hiệu | HUD short |
| machine down | máy bay gặp nạn | HUD short |
| objective / kills | mục tiêu / tiêu diệt | kills label `TIÊU DIỆT` |
| killed in action (KIA) | tử trận | |
| causality glitch | lỗi nhân quả | setting name |
| custom missions | nhiệm vụ tùy chỉnh | |
| mission builder / operation editor | trình dựng nhiệm vụ / trình biên tập chiến dịch | |
| test run | chạy thử | |
| event / trigger | sự kiện / kích hoạt | editor terms |
| waypoint | điểm mốc / điểm đường đi | |
| wave | đợt | attack wave; also `làn sóng` if natural |
| spawn / placement | xuất hiện / vị trí đặt | editor terms |

### TSF, BETA and combat

| English | Vietnamese | Notes |
|---|---|---|
| Tactical Surface Fighter (TSF) | Chiến đấu cơ Mặt đất Chiến thuật (TSF) | usually keep `TSF` |
| BETA | BETA | keep Latin; no plural suffix; count with `con`/`tổng cộng` as natural |
| Soldier-class | lớp Soldier | HUD short: `LỚP SOLDIER` or `SOLDIER` where tight |
| Warrior-class | lớp Warrior | |
| Tank-class | lớp Tank | |
| Grappler-class | lớp Grappler | |
| Destroyer-class | lớp Destroyer | |
| Laser-class | lớp Laser | HUD short: `LỚP LASER` or `LASER` where tight |
| Heavy Laser-class | lớp Heavy Laser | |
| Fort-class | lớp Fort | |
| caste | loại | BETA kind |
| herd / horde / swarm / wave | đàn / bầy đàn / bầy / đợt | |
| Hive | Tổ | BETA hive; `Hive Mind` card name may be adapted (`Trí tuệ Tổ`) |
| jump unit / jump mode | cụm nhảy / chế độ nhảy | |
| NOE / HAF / RTB / FARP / GIDS | NOE / HAF / RTB / FARP / GIDS | keep acronyms |
| chaff | mồi nhiễu | countermeasure; not `pháo sáng` (flare) |
| propellant | nhiên liệu đẩy | HUD may use `NHIÊN LIỆU` |
| heat | nhiệt | HUD may shorten to `NHIỆT` |
| safety / arms | an toàn / kích hoạt vũ khí | `SAFE` = `AN TOÀN`; `ARMS` = `KÍCH HOẠT` |
| terrain assist | hỗ trợ địa hình | |
| formation lock | khóa đội hình | |
| aim assist | hỗ trợ ngắm | |
| soft lock | khóa mềm | |
| dash | lao nhanh | |
| assault cannon | pháo tấn công | Type-87 assault cannon |
| 120 mm cannon | pháo 120 mm | |
| shoulder pintles | giá vũ khí vai | HUD short: `GIÁ VAI` |
| supply pod / resupply | khoang tiếp tế / tiếp tế | |
| forward base | căn cứ tiền phương | |
| firebase | hỏa điểm | |
| evacuation | di tản | civilians/vehicles |
| convoy | đoàn xe | road convoys; naval convoy = `đoàn tàu` |
| hardsuit | bộ giáp cứng | |
| cockpit | buồng lái | |
| sensor | cảm biến | |
| TSF OS / PEEPMASTER / COFEFE / Croaka-Cola / BETA-BASH | unchanged | brands/titles |
| Eight Minutes of Death | Tám Phút Tử Thần | |
| GIDS | GIDS | full term: `Hội chứng phân ly do nguyên tố G` |

### Places, units and operations

Keep operation names, unit names, callsigns, place names and model names in Latin; translate only surrounding
descriptive words.

| English | Vietnamese |
|---|---|
| Japan / Japanese | Nhật Bản / người Nhật |
| Imperial Japanese Army / Imperial forces | Lục quân Đế quốc Nhật / quân đội Đế quốc |
| United Nations (UN) | Liên Hợp Quốc (LHQ) |
| Kitayama Forward Base | Căn cứ tiền phương Kitayama |
| Kitayama valley | thung lũng Kitayama |
| Kamiyama depot | kho tiếp tế Kamiyama |
| Taka Flight / Hotaru Flight / Shiden Flight | Phi đội Taka / Phi đội Hotaru / Phi đội Shiden |
| Thunderbolts / FIREFLIES | unchanged |
| LASERJAGD / REFUGEE EXTRACTION / SEARCH AND DESTROY / THE SEAWALL / BEACHHEAD / THREE GROUPS / THE MINAMIDA LINE | unchanged |
| Type-77 Gekishin / Type-94 Shiranui / Type-89 Kagerou / F-4J / F-15J / A-10 | unchanged |
| Hall of Heroes | Hall of Heroes |

## 5. Special cases

- **Internal keys, debug and machine text:** if an entry is plainly a lookup key, code identifier, debug overlay,
  bug/crash report, protocol string or shader source, keep the **English source unchanged** and flag it in the
  report. Do not invent a Vietnamese translation for code that must match.
- **Acronym-only strings:** `NOE`, `HAF`, `RTB`, `FARP`, `BETA`, `TSF`, `HUD`, `FPS`, `OK`, `AI`, `TSF OS`,
  `LMB`, `RMB`, `Esc`, `Enter`, `Space`, `TAB`, function keys stay as in the source.
- **AI chat system prompts:** left English by design; never translate them in a chunk.
- **English grammar placeholders:** the source has English grammar words inside braces, such as `{her}`,
  `{them}`, `{their}`, `{Their}`, `{THEM}`, `{THEY}`, `{HAS}`, `{s}`, `{theyre}`. Vietnamese has no need for
  these English grammar words: rewrite the sentence naturally without them, keep the real placeholders
  (`{name}`, `{n}`, `{who}`, `%s`, ...) in order, and report the index for `placeholder_exceptions`. Never leave
  an English pronoun or verb form inside a Vietnamese sentence. The common ones are already exempted in
  `work/config.json`.
- **English plural/verb suffix `%s`:** strings such as `%d more sortie%s`, `%d model%s`, `%d TARGET%s HIT`,
  `GROUP%s`, `WIN%s` use `%s` only to add an English plural/verb ending. Vietnamese has no such suffix: rewrite
  the line without that suffix placeholder, keep the real placeholders in order, and report the index for
  `placeholder_exceptions`. Do not invent a Vietnamese syllable via `%s`. Many such indices are already
  exempted; if `import-map` rejects one, report it to the coordinator rather than leaving broken Vietnamese.
- **Faces and markup:** leading `[sad]`, `[happy]`, `[serious]`, `[shy]`, `[neutral]`, `[annoyed]`,
  `[surprised]` tags are engine keys: keep them in English at the very start. Keep `[E]`, `[MMB]`, `[%s]`,
  `<...>` and all `%` format specifiers intact.
- **Shared English strings:** POT msgids are unique and have no `msgctxt`. Pick a translation that works in
  every context listed in `refs`; if two contexts conflict, note it for the coordinator.
- **Puns and card names:** `BETA-BASH` card names and attack names are short, punchy and funny; adapt puns into
  natural Vietnamese where possible, keep rules text precise and `BETA-BASH` in Latin.
- **Voice lines:** spoken aloud at speed; keep them short, natural and consistent for repeated template lines.
- **Versioned files:** the workspace is for 0.7.12; the configured filename is `vi_v<version>.po`; do not run
  install or rename files.

## 6. Voice notes

- Kagari: calm, decisive; short sentences, little wasted motion (`Rõ.`, `Tôi vào.`).
- Tsukikage: quiet, low, slightly fatalistic; not poetic, not flowery.
- Hayabusa: loud, mouthy, nervy; casual/slangy, can run her mouth.
- Kurenai: stern with dry humour; can cut a cadet down in one line.
- Shirasagi: formal, courteous on the surface and merciless underneath; polished, never flustered.
- Kogarashi: loud and cheerful about machines; fast, enthusiastic, affectionate about her TSF.
- Ibuki: warm, a little anxious, always thinking about food.
- Shigure: shy, brilliant, apologetic; hesitation without making her incoherent.
- Yashiro: precise instructor; clean, clipped military Vietnamese.
- Cadets in the story are rookies under fire: fear, adrenaline and bravado should be audible.
- Command Post / unnamed radio voices: neutral, concise, professional; no gendered self-reference.
