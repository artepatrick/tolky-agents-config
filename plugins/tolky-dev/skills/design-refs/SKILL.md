---
name: design-refs
description: >-
  Maintains a personal curated UI reference library: the user picks real sites,
  the agent captures screenshots outside this repo, and writes structured entries
  (borrow / avoid, color roles, type, layout). Use it when the user says "salva
  essa referência", "biblioteca de referências", "captura esse site", "reference
  lock", "inspirações de UI", "adiciona ao design-refs", or wants a primary
  reference before building a frontend.
---

# Design references library

Keep a small personal library of real sites the user chooses. Prefer few strong entries over many weak ones. The agent captures screenshots and writes descriptions. Entries teach taste; they do not copy paid galleries.

Entry shape inspired by Refero-style docs (describe; do not copy paid content): https://doc.refero.design/skill/overview — Refero skill (MIT): https://github.com/referodesign/refero_skill — license https://github.com/referodesign/refero_skill/blob/master/LICENSE. Changes: rewritten and condensed for a personal library outside paid catalogs. `references/index.md` is only a **table template**. `references/entry-template.md` is the entry body template.

Questions, confirmations, and summaries you show the user: write that text in Portuguese (pt-BR). Entry markdown field labels stay in English as in the template unless the user asks for pt-BR prose inside values.

## Limits (read first)

- **Single source of truth:** the live index and entry files live in the library root the user names (outside any repository). `references/index.md` in this skill is a format template only. Do not maintain a second live index inside this repo.
- **NEVER commit third-party screenshots into a repository.** Ask where image files should live (an absolute path outside any repository). Record only those paths in the entry.
- **NEVER paste paid content** from details.so, Refero, Mobbin, or similar (screenshots, Vault code, proprietary write-ups).
- **NEVER copy a whole layout** into the product. Borrow roles and ideas; keep one primary reference.
- **NEVER type, fill, or upload in the browser.** Use only the Chrome DevTools MCP tools that section 2 names. When a page needs a login or a consent choice, ask the user to do it.
- Do not invent sites the user did not choose.
- Do not vendor third-party repos into this skill.

## 1. Library location

1. **Ask** the user for the library root (a folder outside any repository that holds the live index, entry `.md` files, and screenshots). Example: `~/Design/refs`.
2. Create or update the live index at `<library-root>/index.md` using the column layout from `references/index.md` (template only).
3. Categories (folders or tags): `hero`, `nav`, `footer`, `pricing`, `transition`, `preloader`, `cards`, `forms`, `app-ui`, `other`.

## 2. Capture a reference

1. User names the URL (and optional category + why it matters).
2. Open the page with Chrome DevTools MCP: `new_page` or `navigate_page`.
3. `resize_page` and `take_screenshot` for 2–4 useful views (for example 1440 hero, 1440 mid-section, 375 mobile). Pass an absolute `filePath` under the library root. Use `fullPage: true` when the whole page matters.
4. Optional: `take_snapshot` for structure notes; `get_css_styles` on a key node for token hints. Do **not** use `evaluate_script`. Do **not** use the Playwright MCP.
5. Write one entry file from `references/entry-template.md` under the library root:
   - name, source URL, date;
   - what to borrow / what to avoid;
   - colors with roles; typography; layout notes;
   - 2–4 screenshot paths (outside this repo);
   - optional ordered frames for an interaction (description only).

## 3. Index

1. Add one row to the **live** index at `<library-root>/index.md`. Follow the table columns from the template `references/index.md`.
2. Keep the index free of product code. It is a map, not a component kit.
3. Do not append live rows to this skill's `references/index.md`.

## 4. Use in a design task (reference lock)

1. Search the live library index by category and goal.
2. Pick **ONE primary** entry. Optionally at most **TWO** secondary entries for narrow details.
3. Write a short **reference lock** in Portuguese (pt-BR) for the user: primary name, what is borrowed, what is forbidden to copy, token roles to preserve.
4. Hand the lock to `design-direction` / implementation. Review later with `design-review`.

## 5. Maintenance

1. Prefer fewer strong entries over many weak ones.
2. Refresh screenshots when a live site changes and the entry still matters.
3. Remove or archive an entry when the user no longer wants that taste signal.
4. When an entry is only a short interaction (preloader, page transition), store 2–4 ordered frame screenshots and describe the sequence; still no proprietary code dumps.

## 6. Handoff

1. A design task without a library hit still needs a primary reference: ask the user for a live URL and offer to capture it first.
2. Pass the reference lock into `design-direction` before token finalization when both skills run.
3. `design-review` should open the primary entry screenshots next to the before/after captures when paths are available.
