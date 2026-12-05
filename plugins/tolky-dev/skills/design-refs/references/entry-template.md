# Reference entry template

Save one file per site or interaction under the library root the user chose. Screenshot files stay outside any repository. Fill every field; use `TBD` only for unknowns.

Format inspired by Refero-style style docs (describe; do not copy paid content): https://doc.refero.design/skill/overview — Refero skill (MIT): https://github.com/referodesign/refero_skill — license https://github.com/referodesign/refero_skill/blob/master/LICENSE. Changes: rewritten and condensed.

```md
# <Name>

- **slug:** <kebab-case>
- **source_url:** https://…
- **category:** hero | nav | footer | pricing | transition | preloader | cards | forms | app-ui | other
- **captured_at:** YYYY-MM-DD
- **library_path:** <absolute folder with screenshots and this file>

## Why it is here

One or two sentences: what taste signal this entry carries for our work.

## Borrow

- …
- …

## Avoid

- … (including anything too brand-specific to reuse)

## Colors (roles)

| Role | Value | Notes |
|---|---|---|
| background | #… | |
| surface | #… | |
| text | #… | |
| accent | #… | CTA-only? |
| border | #… | |

## Typography

- Display / headline: …
- Body: …
- Notes (scale, weight, measure): …

## Layout

- Structure: …
- Rhythm / spacing feel: …
- Alignment: …
- Breakpoints worth copying ideas from: …

## Screenshots

Paths must be an absolute path outside any repository. Never commit these binaries. Prefer `fullPage: true` when capturing whole pages.

| Label | Path | Width |
|---|---|---|
| hero-desktop | /ABS/path/…png | 1440 |
| section-desktop | /ABS/path/…png | 1440 |
| mobile | /ABS/path/…png | 375 |

## Interaction frames (optional)

Ordered description only (no scraped proprietary code):

1. Frame — what happens
2. Frame — what happens

## Reference lock snippet

When this entry is primary: paste into the session lock.

- Borrow: …
- Do not copy: …
- Preserve roles: …
```
