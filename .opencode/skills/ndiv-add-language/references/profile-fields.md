# `work/profile.json` and `work/config.json` field reference

Two workspace files drive validation and the prompt. They overlap in purpose but are not
interchangeable: `profile.json` holds mechanical rules the validator can check generically,
while `config.json` holds the per-language term lists and runner settings.

## `work/profile.json`

Read by the repository CLI (`tools/ndiv_loc.py`: `import-map`, `repair-map`, `validate`,
`consistency`) and by the runner's prompt builder (`runner/prompt.py`). Keep it small
and unambiguous: the whole file (minus `notes`) is pasted into the system prompt as
"Profile", and `notes` is appended as a separate prompt rule.

| Field | Type | What it does |
|---|---|---|
| `name` | string | Profile id; use the language code (e.g. `la`). |
| `language` | string | Display name (e.g. `Latin`). |
| `question_mark` | string or null | The language's question mark, shown to the model when `forbid_ascii_question` is true (e.g. `；`-style Greek `;`, CJK `？`). Use `"?"` or `null` when ASCII `?` is normal. |
| `forbid_ascii_question` | bool | When `true`, a translation that differs from the source and contains an ASCII `?` outside placeholders is a **validation error** (and a consistency finding). Set `false` for Latin-script languages that use `?`. |
| `accented_uppercase_chars` | string | Characters (e.g. Greek `άέήίόύώ`) that must not appear as uppercase in an ALL-CAPS source string (a source with no lowercase ASCII letters). Empty string disables the check. |
| `target_script_regex` | regex string or null | If set, a translation that differs from the source and does not match the regex produces a **warning** ("no X characters"), never an error. Useful for CJK/Cyrillic/etc.; leave `null` for Latin-script languages or use a broad Latin range such as `[A-Za-z\u00C0-\u024F]`. |
| `target_script_name` | string | Label used in that warning (e.g. `Chinese`, `Latin`). |
| `transliteration_traps` | list of strings | The consistency check reports `name-transliterated` when any of these strings appears in a translation (case-insensitive). Use when names must stay in Latin and transliterations are a known temptation; usually `[]`. |
| `notes` | string | Free-text guidance appended to the system prompt as "Profile notes". Use it for register, spelling/variety, script and punctuation choices that the glossary also states. Remove any `TODO` before committing a finished language. |

The validator also always enforces these language-neutral rules, regardless of profile:
placeholders (except the grammar-only drops below), number of newlines, leading
and trailing whitespace, leading face tags (`[sad]` etc.), no U+FFFD, non-empty translation.
Warnings (not errors): identical-to-English, long UI translation, missing target script.

In the finished catalogue, `validate` accepts a translation that drops only grammar placeholders
(English plural `%s` glued after a word, brace pronoun/aux slots like `{her}`, `{them}`,
`{theyre}`, `{HAS}`) and reports it as a warning. Newly translated strings must still keep them.
Every other validator error goes back to the model and, if still failing, falls back to English.

## `work/config.json`

Never delete keys from the scaffolded file. The relevant fields:

| Field | What it does |
|---|---|
| `lang`, `language_name` | Language code (must match the folder suffix) and display name shown in plans, reports and PRs. |
| `po_language` | Label written into the exported `.po` and used as the in-game language name (e.g. `日本語`, `繁體中文`, `Latina`). |
| `pot`, `output` | Workspace-relative paths; keep `data/source.pot` and `out/<lang>.po`. |
| `install_filename` | Deliverable name pattern containing `{version}`, e.g. `Latina_{version}.po`. The runner writes `dist/<pattern with version>`; locale names like `日本語_{version}.po` are the convention for existing languages. |
| `translation_version` | Baseline version label. Plain strictly increasing integer; legacy `vM.m.p` migrates through its patch number (`v1.0.1` → next `2`). Starting at `"0"` (or `v1.0.0`) makes the first output `1`. Existing numeric/legacy versions in `dist/` or `releases/` raise the baseline. |
| `names` | Proper names that must survive untranslated. `consistency` reports `name-dropped` when a name occurs in the source but not in the translation (ASCII lookarounds, case-insensitive). |
| `terms` | List of `{label, source, target}` regex rules. When `source` matches the English, `target` must match the normalized translation; otherwise `consistency` reports `term`. Each rule goes into the prompt's "Term checks" section. Keep targets conservative: alternatives separated by `|` may include the Latin term as a fallback. |
| `keep_latin` | Same shape as `terms`, for acronyms and brand names that must stay in Latin (`BETA`, `TSF`, `NOE`, `HAF`, `RTB`, `FARP`, `GIDS`, `TSF OS`, `PEEPMASTER`, `COFEFE`, `Croaka-Cola`, `BETA-BASH`). Both the prompt and `consistency` use it. |
| `translate_names` | Exact `msgid` strings that the built-in name skip rules would leave in English but this language translates, such as TSF model labels in Japanese. |
| `dev_ids`, `skip_name_ids`, `ndiv_076_rules`, `chunk_targets` | Layer/chunking controls copied from the template; leave untouched unless a language-specific skip list is genuinely needed. `dev_ids` and `skip_name_ids` are POT indices (they move when the game adds entries). The built-in NDIV 0.7.6 skip rules enabled by `ndiv_076_rules` match exact English `msgid` strings, so they keep working across POT updates. |

The `names` and `keep_latin` defaults in the scaffold are language-neutral: names stay in
Latin script uninflected and acronyms/brands stay Latin unless the requester decides
otherwise. If names should be localised, change the glossary section, set `names` to `[]`
(or the list that still applies) and put likely transliterations in `transliteration_traps`.
