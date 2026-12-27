---
name: NDIV process a fix-request issue
description: Use when the user asks to process or triage a GitHub issue created from the "Localisation fix request" issue form in ndiv-localisation-automation (screenshots of in-game text plus a list of what looks wrong). Turns a human-reviewed issue into a fix request via the ndiv-fix-string workflow. Issues are an intake queue — only process one after a human has reviewed and approved the request.
---

# Process a localisation fix-request issue

Issues from `.github/ISSUE_TEMPLATE/localisation-fix.yml` are an **intake queue**. They
are not processed automatically. Only turn an issue into a fix request when the user (a
maintainer) has reviewed it and asked you to proceed.

## 1. Read the issue

Fetch the issue body and comments (via the GitHub API or `gh issue view <number>`; use the
configured credentials without printing tokens). Extract:

- **Screenshots**: inline image links in the `Screenshots` section. View or
  download the images to read the in-game text. If the text is unreadable or the image is
  missing, ask the user rather than guessing.
- **What looks wrong?**: a list of problems. Treat each item as its own string to locate
  and fix. Any suggested wording is in here too.

The form does not ask for the language. Identify it from the screenshots, and ask if unsure.

## 2. Locate the string

Find the matching player-layer entry in
`translations/ndiv_translation_<lang>/out/<lang>.po`: match the English `msgid` against
the screenshot text (accounting for formatting/placeholders) and check the current
`msgstr`. If several entries match or the screenshot text is partial, ask the user to
confirm the exact `msgid` with candidate quotes. Never guess silently.

## 3. Submit the fix

Follow the `ndiv-fix-string` skill:

- User supplied corrected wording → add a request with `"translation"` set to that wording.
- Only "looks wrong" → add a request with `"translation": null` and a clear `"problem"`
  derived from the issue (include the screenshot context).
- Either append to `translations/ndiv_translation_<lang>/work/fix_requests.json` and push to
  `main` (or run the inline `workflow_dispatch` with `languages=<lang>` and `fix_msgid=...`
  if the user prefers no repo edit).

Mention the issue number in the request `id` or `problem` if helpful, and after the run
report the PR URL so the maintainer can track it. Do not close the issue automatically
unless the user asks; a maintainer closes it after the fix PR merges.
