# Glossary and style guide — Brazilian Portuguese (pt_BR)

Status: **approved for the first translation pass.** These decisions are binding for translators. Keep
the glossary and the matching regex rules in `work/config.json` in sync; `consistency` checks the
rules against the catalogue.

## 1. Language and style

- **Language/script:** Brazilian Portuguese, Latin script, standard Brazilian spelling and vocabulary under
  the 1990 Acordo Ortográfico (e.g. `ação`, `ideia`, `objeto`, `voo`, `herói`). Use Brazilian forms only —
  `você`, gerund progressives (`está fazendo`, not `está a fazer`), `ônibus`, `celular`, `time`, `contato`.
  Never use `tu` or European Portuguese vocabulary/grammar.
- **Register:** direct, military, cinematic, natural Brazilian Portuguese. Officers speak in a formal but
  plain register (`senhor`/`senhora`, rank + name); peers and cadets speak colloquially but not caricaturally.
  Swearing is allowed where the English is coarse; use natural Brazilian swear words and keep the intensity.
- **UI voice:** short labels are nominal (`Configurações`, `Hangar`, `Surtida`); instructions are concise
  imperatives built with `você`/third-person verb forms (`Selecione...`, `Pressione R`, `Aperte...`). Address the
  player as `você` (never `tu`; avoid `a gente` in UI). Keep labels short enough for menus and the HUD.
- **Gender:** Brazilian Portuguese marks gender on adjectives, participles and some nouns. Use
  `work/speaker_map.md` for named characters (Yuma, Kagari, Tsukikage, Hayabusa, Kurenai, Shirasagi, Kogarashi,
  Ibuki, Shigure, Yashiro, Tachibana, Morishita, Kurosawa, Asakura are female; Kuze, Arima, Oba, Ogata,
  Iwasaki, Fujimura are male; generic radio voices are neutral). Female officers take feminine titles where
  the language has one (`Capitã Kurenai`, `Tenente Yashiro`). In story text the player is Yuma (female), so
  feminine agreement about her is correct. In playtesting and multiplayer the player's pilot has no fixed
  gender: rewrite around adjectives/participles that would agree with the player (e.g. `Aeronave destruída`,
  `Você caiu?`, `Unidade perdida`, `Piloto a bordo?`) and use impersonal or noun-subject constructions rather
  than guessing `o`/`a`. Never write `você está pronto` or similar for the unnamed player.
- **Capitals and punctuation:** questions and exclamations use ASCII `?` and `!`. Use standard Brazilian
  punctuation: comma, colon, semicolon, period, parentheses, curly double quotes `“...”` in prose, em dash `—`
  for dialogue breaks, and `...` or `…` for ellipses (match the source's style). Never use « ». **Keep
  Portuguese accents in ALL-CAPS labels** (`MISSÃO`, `CONFIGURAÇÕES`, `NÃO`, `SURTIDA`); ALL-CAPS source labels
  stay ALL-CAPS in Portuguese, mixed-case sentences use normal sentence case. Keep source symbols inside
  formats and placeholders.
- **Numbers and units:** keep numeric placeholders and format specifiers unchanged. In prose, write decimals
  with a comma (`0,5 s`) when the source number is spelled out as text; never edit a number inside a format
  specifier. Keep short HUD unit symbols (`km`, `m`, `mm`, `s`, `%`) as in the source; write units normally
  in prose.
- **Structure:** preserve exact placeholder order and spelling, newline counts, leading/trailing spaces,
  face tags (`[sad]`, `[happy]`, ...) and decorative Japanese. Rewrite around placeholders instead of
  moving or declining them.
- **Japanese:** keep decorative Japanese titles and the Japanese line of bilingual subtitles; translate
  only the English component.

## 2. Proper names and callsigns

**Decision: proper names, callsigns, units, operations, models and brands stay exactly as in the English
source (Latin script, no Portuguese accents added) and are not inflected or translated.**

| English | In translation | Notes |
|---|---|---|
| Yuma Kirishima | Yuma Kirishima | protagonist, female, HOTARU-4 |
| Kagari, Tsukikage, Hayabusa, Kurenai, Shirasagi, Kogarashi, Ibuki, Shigure, Yashiro | unchanged | characters |
| Tachibana, Morishita, Ogata, Kurosawa, Iwasaki, Fujimura, Asakura, Kuze, Oba, Arima | unchanged | characters |
| Kitayama, Kashgar, Kamiyama, Osaka, Kyoto, ... | unchanged | places and bases; translate descriptive words around them, e.g. `Base Avançada Kitayama` |
| TAKA, HOTARU, SHIDEN, Thunderbolts, FIREFLIES, Hall of Heroes | unchanged | units, nicknames, named places |
| LASERJAGD, THE SEAWALL, REFUGEE EXTRACTION, SEARCH AND DESTROY, BEACHHEAD, THREE GROUPS, THE MINAMIDA LINE | unchanged | operation names |
| Type-77 Gekishin, Type-94 Shiranui, F-4J, F-15J, A-10, Type-79, Type-87, Type-92 | unchanged | model/weapon designations |
| PEEPMASTER, COFEFE, Croaka-Cola, BETA-BASH | unchanged | brands and game titles |
| Countries (Japan, Germany, ...) | normal Portuguese form, e.g. `Japão`, `Alemanha` | countries are translated |

- Translate ranks, titles and descriptive words; keep names unchanged. A translated title normally precedes
  the name (`Capitã Kurenai`, `Tenente Yashiro`, `Major Oba`). Female `Capitão` is `Capitã`; `Tenente`,
  `Major`, `Coronel`, `Cadete` and `General` are common-gender forms.
- Do not add Portuguese articles, plurals or suffixes inside a proper name; articles before names in running
  prose (`a Capitã Kurenai`, `a Esquadrilha HOTARU`) are normal, but the name itself never changes.
- Record any name you had to work around in the chunk report.

## 3. Ranks and forms of address

| English | Translation | Abbreviation / address form |
|---|---|---|
| Cadet | Cadete | Cad. — address a cadet as `Cadete` or by surname |
| 2nd Lt. / Second Lieutenant | 2º Tenente | 2º Ten. |
| 1st Lt. / First Lieutenant | 1º Tenente | 1º Ten. — address as `Tenente` |
| Capt. / Captain | Capitão (fem. Capitã) | Cap. — address as `Capitão`/`Capitã` or `senhor(a)` |
| Maj. / Major | Major | Maj. — address as `Major` or `senhor` |
| Lt. Col. / Lieutenant Colonel | Tenente-Coronel | Ten.-Cel. — address as `Coronel` or `Tenente-Coronel` |
| Col. / Colonel | Coronel | Cel. — address as `Coronel` or `senhor` |
| Maj. Gen. / Major General | Major-General | Maj.-Gen. — address as `General` or `senhor` |
| Corporal | Cabo | Cb. |

- Subordinates address superiors by rank + name, by rank alone (`Capitã`, `Major`, `Coronel`, `General`), or
  with `senhor`/`senhora` when the English is deferential; superiors address cadets as `Cadete` or by surname.
  Peers use first names or callsigns. Keep rank abbreviations in narrow HUD slots.
- Use feminine forms only for female officers where a distinct form exists (`Capitã Kurenai`); never invent
  feminine forms for common-gender ranks (`Tenente`, `Major`, `Coronel`).

## 4. Core terminology

Keep these forms consistent. Accents and gender/number inflection follow normal Portuguese grammar, but
the glossary form is the preferred one; the regex targets in `work/config.json` are matched against
accent-stripped lowercase text (e.g. `missão` → `missao`, `esquadrilha` → `esquadrilha`).

### Game and UI

| English | Translation | Notes |
|---|---|---|
| Never Die in Vain | unchanged | title; never translate the game title |
| settings | Configurações | UI |
| single player / multiplayer | Um jogador / Multijogador | separate labels |
| playtesting | Teste de jogo | |
| developer menu | Menu do desenvolvedor | |
| mods | Mods | |
| credits | Créditos | |
| sortie | Surtida | verb `sair em surtida`; HUD `SURTIDA` |
| mission | Missão | distinguish from sortie and operation |
| operation | Operação | |
| mission board | Quadro de missões | |
| briefing / debrief | Briefing / Debriefing | UI labels; in prose `briefing` / `relatório pós-surtida` |
| wing | Ala | formation/group, e.g. `a Ala da Capitã Kurenai` |
| flight | Esquadrilha | e.g. `Esquadrilha TAKA`; name unchanged |
| wingman / wingmate | Companheiro de asa / Companheiro de esquadrilha | |
| flight lead | Líder de esquadrilha | HUD `LÍDER` |
| lobby / hangar / loadout | Saguão / Hangar / Equipamento | |
| TSF model | Modelo de TSF | |
| pilot / cadet | Piloto / Cadete | |
| simulator | Simulador | |
| mission complete | Missão concluída | |
| signal lost / machine down | Sinal perdido / Máquina abatida | |
| objective / kills | Objetivo / Abates | kills = `abates`, standard game term |
| killed in action | Morto em combate | status label; neutral alternative `Baixa em combate` |
| causality glitch | Falha de causalidade | setting name |

### TSF, BETA and combat

| English | Translation | Notes |
|---|---|---|
| Tactical Surface Fighter (TSF) | unchanged | keep `TSF`; give the full term only where the source spells it out |
| BETA | BETA | unchanged; treat as masculine plural in prose (`os BETA`, `BETA abatidos`), no plural `-s` |
| Soldier-class | Soldier | |
| Warrior-class | Warrior | |
| Tank-class | Tank | |
| Grappler-class | Grappler | |
| Destroyer-class | Destroyer | |
| Laser-class | Laser | short HUD form `LASER` |
| Heavy Laser-class | Heavy Laser | |
| Fort-class | Fort | |
| caste / herd / horde / swarm / wave | Casta / Manada / Horda / Enxame / Onda | |
| Hive | unchanged | |
| jump unit | unchanged | |
| jump mode | Modo de salto | |
| NOE / HAF / RTB / FARP | NOE / HAF / RTB / FARP | keep the acronyms |
| chaff / propellant / heat | Chaff / Propelente / Calor | chaff stays `Chaff` (countermeasure, not flare/`sinalizador`) |
| safety / arms | Segurança / Armamento | safety = weapon safety |
| terrain assist / formation lock / aim assist | Assistência de terreno / Travamento de formação / Assistência de mira | |
| soft lock / dash | Travamento suave / Impulso | |
| assault cannon / 120 mm cannon | Canhão de assalto / Canhão de 120 mm | |
| shoulder pintles | Suportes de ombro | short HUD form may be `SUPORTES` |
| supply pod / resupply | Cápsula de suprimentos / Reabastecimento | |
| forward base / firebase / evacuation / convoy | Base avançada / Base de fogo / Evacuação / Comboio (land), Comboio naval (naval) | choose convoy wording by context |
| hardsuit / cockpit / sensor | Traje reforçado / Cabine / Sensor | |
| TSF OS / PEEPMASTER / COFEFE / Croaka-Cola / BETA-BASH | unchanged | brands and titles |
| Eight Minutes of Death / GIDS | Oito Minutos de Morte / GIDS | translate the term, keep `GIDS` |
| AI | IA | Portuguese acronym for artificial intelligence; never `AI` in prose |

### Universe terms stay in English

**Decision (user, December 2026): BETA class names, `Hive`, `jump unit`, `Tactical Surface Fighter` and
callsigns stay in English, uninflected.** Russian players found the translated forms wrong.

- **Drop the `-class` postfix:** `Laser-class` is `Laser`, or `Lasers` when the source means several; `LASER-CLASS` is
  `LASER`. Otherwise keep the source's form, number and capitals: `Grapplers`, `jump units`. Write `Hive` with a capital in prose.
- This includes a bare name that means the BETA (`a Destroyer`, `Grapplers`). Ordinary tanks, fuel tanks,
  human soldiers, laser beams, laser warnings and the laser ceiling are translated.
- Short labels that can mean either (`TANK`, `TANKS`, `LASER`, `LASERS`, `SOLDIER`) stay in English.
- **Number callsigns:** a pilot or ship called by number stays in English: `Chega de conversa, Three.` So does
  Kurenai's `fireflies`. Counts (`dois minutos`) and numbered places, boats and units (`Bateria Três`) are translated.
- **Grammar:** BETA names are masculine and take the English plural: `o Laser`, `os Lasers`. `a Hive`, `a jump unit`.

### Places, units, operations

Keep the names unchanged; translate only the generic words around them, e.g. `Base Avançada Kitayama`,
`Esquadrilha HOTARU`, `Ala Kurenai`, `Líder de esquadrilha Kagari`. Operation names stay exactly as in the
source.

## 5. Special cases

- **Internal keys / debug / machine text:** if an entry is plainly a lookup key, code identifier or
  debug overlay, keep the English source unchanged and flag it in the chunk report. Do not translate it.
- **Acronym-only strings:** leave identical or empty (the game falls back to English). Add them to
  `skip_name_ids` only if the validator should treat them as non-player. `CP`, `HUD`, `FPS`, `OK` stay as in
  the source; `AI` becomes `IA`.
- **Placeholders that are English grammar words** (`{their}`, `{her}`, `{them}`, `{HAS}`, `{THEY}`, `{s}`):
  rewrite the sentence naturally without them and report the index for `placeholder_exceptions`. Never leave
  an English pronoun or verb placeholder in a Portuguese sentence.
- **English plural suffix `%s`** (e.g. `%d sortie%s`): the `%s` slot must stay in place, so a Portuguese
  suffix cannot replace it. Keep the Portuguese noun plus `%s` (`%d surtida%s`) and flag the entry for a
  possible code-side fix; never drop or move the `%s`.
- **Shared English strings:** POT msgids are unique and have no `msgctxt`. Pick a translation that works
  in every context listed in `refs`; if two contexts conflict, note it for the coordinator.
- **Puns in card names:** follow section 2 for proper names; adapt card-name puns creatively in Portuguese
  where the glossary allows it.
- **Language-specific pitfalls:** never use `tu` or European forms; keep accents in ALL-CAPS labels; do not
  gender the playtesting/multiplayer player; write `IA`, not `AI`; keep `BETA` uninflected in number.
- **Versioned files:** the active game file follows `<install_filename>` in `work/config.json`
  (`Portuguese_<version>.po`). Never rename an existing `.po`; optional archive copies go to
  `releases/<lang>_<version>.po` only.
