---
name: design-review
description: >-
  Runs the UI in the browser, screenshots at 375, 768, 1280 and 1440 px with the
  Chrome DevTools MCP, compares against DESIGN.md and anti-patterns, checks
  Web Interface Guidelines-style quality floor items, reports findings in pt-BR,
  and applies at most three fix rounds only when the user asked for fixes. Use it
  when the user says "revisa o visual", "review de UI", "tira prints e compara",
  "passa o design-review", "isso parece IA", "checklist visual", or before a PR
  that changes frontend UI.
---

# Design review (screenshot loop)

Verify the built UI against the design lock and a quality floor. Prefer a clean-context reviewer: this skill may run as a **separate reviewer subagent** (or Orca worker) that does not implement features in the same breath.

Checklist details: `references/checklist.md`. Anti-patterns path (same in every step): `../design-direction/references/anti-patterns.md`, relative to this skill folder. The `design-direction` skill is the sibling folder in the `skills/` folder of this plugin (`${CLAUDE_PLUGIN_ROOT}/skills/design-direction`).

Guideline ideas adapted from Vercel Web Interface Guidelines (MIT): https://vercel.com/design/guidelines — skill/repo https://github.com/vercel-labs/web-interface-guidelines — license https://github.com/vercel-labs/web-interface-guidelines/blob/main/LICENSE. Changes: rewritten and condensed.

Write the final report and any ask prompts in Portuguese (pt-BR).

## Limits (read first)

- Use the **Chrome DevTools MCP** already enabled for this machine. Allowed tools: `take_screenshot`, `resize_page`, `emulate`, `navigate_page`, `new_page`, `take_snapshot`, `get_css_styles`, `lighthouse_audit`, `click`, `press_key`.
- **Never type into forms.** Do not use `fill`, `fill_form`, `type_text`, or any tool that enters text. Use `click` and `press_key` only for focus order and Tab navigation checks, or to open a non-form UI state (for example a menu). `press_key` takes only `Tab`, `Shift+Tab` and `Escape`: never `Enter`, a character key or a shortcut. Never `click` a control that submits, saves, deletes, sends, pays or logs out. `emulate` takes only `prefersReducedMotion` and `colorScheme`: never `extraHttpHeaders` or `userAgent`. **Ask the user to perform any login themselves.**
- **Do NOT** call `evaluate_script`. **Do NOT** use the Playwright MCP for this skill.
- **Report first.** Apply fix rounds only when the user asked for fixes. At most 3 fix rounds after the baseline.
- **NEVER stop a process you did not start.** Prefer a free port; ask the user to start the app when needed.
- Do not invent content to make screenshots look finished.
- Save screenshots with an absolute `filePath` outside the project repo. Never commit screenshot files.

## 1. Inputs

1. URL or local app command + path. Confirm the page under review.
2. Read `DESIGN.md` and `PRODUCT.md` when present. Read any reference lock from the session or `design-refs`.
3. If the project has **no DESIGN.md**, skip checklist section A (direction lock / DESIGN conformance). Tell the user in Portuguese (pt-BR) and offer to run `design-system` first.
4. Read `../design-direction/references/anti-patterns.md`.
5. Decide: run in this session, or as a separate reviewer subagent with a clean context (recommended after large UI work).

## 2. Baseline screenshots

1. Start or reach the app. Probe with HTTP before browsing.
2. `new_page` or `navigate_page` to the target. If login is required, ask the user to log in in the browser, then continue.
3. For each width **375, 768, 1280, 1440**: `resize_page`, then `take_screenshot` with `fullPage: true` when reviewing whole pages, and an absolute `filePath` outside the project repo (for example under the session scratchpad). Name files clearly (`before-375.png`, …).
4. `emulate` with `prefersReducedMotion: "reduce"`, then compare with the baseline (required item C3). Optional: add `colorScheme: "dark"` in the same call when the product supports a dark scheme, because each `emulate` call replaces the earlier settings.
5. `take_snapshot` once per key state for structure and names. Spot-check focus styles and colors with `get_css_styles` when needed. Use `press_key` (Tab) and `click` to check focus order; never type form values.
6. Optional: `lighthouse_audit` for accessibility signals (not a substitute for the checklist).

## 3. Compare

Score with `references/checklist.md`:

1. If DESIGN.md exists: match tokens and the reference lock (section A). If missing: skip A.
2. Anti-pattern tells (required vs recommended per the checklist).
3. Quality floor required items: C1–C5 and B6.
4. Recommended and optional items as listed in the checklist.

Mark each item pass / fail / skipped with evidence (screenshot path or snapshot note).

## 4. Fix rounds (max 3, only if asked)

1. Default: report findings only. Do not edit the product UI unless the user asked for fixes.
2. When the user asked for fixes: fix the highest-impact required failures first (broken layout, contrast, focus, content honesty). At most 3 rounds.
3. Re-screenshot only the widths that failed, with the same absolute `filePath` rules and `fullPage: true` for whole pages.
4. Stop after 3 rounds or when all required items pass.

## 5. Report

Write the report in Portuguese (pt-BR):

1. Verdict in one or two sentences.
2. Table of checklist results (required / recommended / optional / skipped).
3. Before/after screenshot paths per width (after only when fixes ran).
4. What changed in each round (or "sem correções: só relatório").
5. What remains and what this review did not cover.

Offer to attach screenshots to the PR when the user wants that. Screenshots stay outside the repo unless the user explicitly asks otherwise.

## 6. Reviewer subagent

When this skill runs as a separate reviewer:

1. Give it the URL, DESIGN.md path (or "missing"), reference lock, the absolute path of `../design-direction/references/anti-patterns.md`, and an absolute screenshot output directory outside the project repo.
2. It reports failures with evidence. A reviewer subagent that runs in-process only reports: an agent that edits files runs in the main session or as a visible worker. The fix rounds run there, and **only** when the user asked for fixes.
3. It must not expand scope into unrelated refactors or dependency changes.
