---
name: design-direction
description: >-
  Before coding a frontend (site, landing page, or app UI), writes a short visual
  brief, a token plan, one primary reference, and one bold move, then checks the
  anti-pattern list so the result is not generic AI-looking. Use it when the user
  says "direção visual", "brief de design", "plano de tokens", "não quero cara de
  IA", "antes de codar a UI", "escolhe a direção estética", or starts a new page
  or redesign without a clear visual plan.
---

# Design direction

Write a visual plan before any UI code. The plan must fit this subject, this audience, and this goal. A generic "SaaS purple" plan fails.

Source ideas adapted (not copied wholesale). Changes: rewritten and condensed.
- Anthropic `frontend-design` skill (Apache-2.0): https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md — license https://github.com/anthropics/skills/blob/main/skills/frontend-design/LICENSE.txt
- Hallmark (MIT): https://github.com/Nutlope/hallmark — license https://github.com/Nutlope/hallmark/blob/main/LICENSE
- Taste Skill (MIT): https://github.com/Leonxlnx/taste-skill — license https://github.com/Leonxlnx/taste-skill/blob/main/LICENSE
- unslop (CC BY 4.0) by Damir Sokolovsky: https://github.com/heydamir/unslop, license https://github.com/heydamir/unslop/blob/main/LICENSE. Changes: rewritten and condensed.

See `references/anti-patterns.md`.

Questions and the brief you show the user: write that text in Portuguese (pt-BR).

## Limits (read first)

- **NEVER start coding** until the brief, the token plan, the primary reference, and the bold move exist, the anti-pattern check is done, **and the user approves the direction**.
- **NEVER invent facts, metrics, testimonials, logos, or product claims.** Leave a clear placeholder when the brief lacks content.
- **ONE primary reference** and **ONE bold move** only. Secondary references may lend a small detail; they must not rewrite the direction.
- Do not load third-party UI-taste skills (for example the sources above) in the same pass. This skill owns direction for this task. `design-refs` and `design-system` work together with it. To fix an existing screen that looks AI-made, use `design-polish`.
- Keep the plan short. Details stay in `references/anti-patterns.md`.

## 1. Brief

Ask only what is missing. Confirm with the user when the subject or audience is unclear.

Write, in Portuguese (pt-BR):

1. **Assunto** — what the product or page is.
2. **Público** — who it is for.
3. **Objetivo** — the one job of this screen (sign up, explain, buy, use a tool).
4. **Tom** — two or three concrete adjectives (for example: precise, calm, a little warm). Never a word that fits every template: clean, modern, sleek, minimal, premium, limpo, moderno, minimalista, elegante.
5. **Mundo** — the place or material the product belongs to (a note app near paper and ink, a monitoring tool near instruments and night shifts). The Mundo sets the tint of the neutrals, the accent, and the visual.
6. **Momentos** — one or two places with rich color and detail, from the product itself (a chart with one color per series). The chrome (navigation, buttons, borders, labels) stays quiet.
7. **Assinatura** — one small detail that only this product has, used the same way everywhere (a live status dot, keycaps, a route line). One detail, not five.

Derive Mundo, Momentos, and Assinatura from what the product does and who it is for, never from a trend. The examples only show the form of an answer.

Ground every later choice in this brief. A toy site and a finance dashboard must not share the same look.

## 2. Token plan (pass 1)

Write a compact plan before code:

1. **Colors (4–6)** — each with hex and role (`background`, `text`, `accent`, `border`, `surface`, …); roles stay fixed (a CTA-only accent stays CTA-only). The Mundo gives the accent and tints the neutrals (apps and dashboards keep near-neutral surfaces), and rich color goes only into the Momentos.
2. **Typography (2 roles)** — display/headline and body (a second family only when the roles stay clearly distinct). Name the faces and a short type scale (for example: 14 / 16 / 20 / 28 / 40).
3. **Spacing** — a small scale (for example: 4 / 8 / 16 / 24 / 40 / 64) and how sections breathe.
4. **Layout concept** — one sentence plus a tiny ASCII wireframe. State alignment (left, split, or rare center).
5. **Motion intent** — none, or one orchestrated moment. Prefer `transform` / `opacity` only.

## 3. Reference and bold move

1. Pick **ONE primary reference**: a live site the user names, an entry from `design-refs`, or a short written north star. Say what to borrow (type, color roles, layout rhythm) and what to leave alone.
2. Pick **ONE bold move**: one memorable element (type treatment, hero media, a single motion, an unusual layout). The bold move lives inside the main Momento of the brief; a second Momento stays smaller, and everything else stays quiet.
3. Optional: at most two secondary references for narrow details (one control, one spacing idea). Preserve token roles from the primary plan.

## 4. Anti-pattern check (pass 2)

Read `references/anti-patterns.md`. Revise any part of the plan that matches a tell (purple gradients, Inter everywhere, all-caps eyebrows, identical card grids, emoji icons, fake stats, centered-everything, and the rest of the list).

Say what you changed and why. The brief wins when it asks for a look that is also on the list; then it is a choice, not a default.

Then run the template test: swap the product name for the name of another product. If the plan still fits, push the direction harder in the copy, the Momentos, and the Assinatura.

## 5. Lock and hand off

1. Show the user the brief, token plan, primary reference, bold move, and anti-pattern notes in Portuguese (pt-BR).
2. **Wait for the user's approval of this direction before any implementation.** Do not code until the user approves.
3. For a new or existing product, offer `design-system` next so `DESIGN.md` / `PRODUCT.md` keep the tokens across sessions.
4. After approval, implement from this lock. For a screenshot review after build, use `design-review`.

## 6. While coding

1. Build from real content in the brief. Placeholders must look like placeholders.
2. Spend boldness only on the chosen bold move. Cut extra decoration before you ship.
3. If the implementation matches a tell on the anti-pattern list, stop and re-check pass 2.
4. After the first meaningful render, prefer `design-review` over ad-hoc screenshots alone.
