---
name: design-system
description: >-
  Creates or updates DESIGN.md (tokens with values and rationale) and PRODUCT.md
  (audience, goal, voice) in the target project so later sessions keep the same
  visual and product direction. Extracts tokens from existing code when present.
  Use it when the user says "cria o DESIGN.md", "documenta o design system",
  "gera o PRODUCT.md", "extrai os tokens do código", "padroniza a identidade
  visual", or when a frontend project has no persistent design docs.
---

# Design system docs

Persist the visual system and the product voice in the target project. Later sessions read these files instead of reinventing the look.

Source ideas adapted (not copied wholesale). Changes: rewritten and condensed.
- google-labs-code `design.md` format (Apache-2.0): https://github.com/google-labs-code/design.md — license https://github.com/google-labs-code/design.md/blob/main/LICENSE
- Impeccable `init` / `document` flow idea (Apache-2.0): https://github.com/pbakaus/impeccable — license https://github.com/pbakaus/impeccable/blob/main/LICENSE

Templates: `references/design-md-template.md`, `references/product-md-template.md`.

Text you show the user (summary, questions, PR notes): write that text in Portuguese (pt-BR). File bodies follow the English templates unless the project already writes them in Portuguese.

## Limits (read first)

- **Edit the target project**, not the plugin that holds this skill, unless the user asks to change this skill.
- **NEVER invent brand facts** (metrics, customers, claims). Mark gaps in PRODUCT.md.
- Prefer extraction from code and existing UI over inventing a system with no evidence.
- Do not add npm dependencies for this skill. Optional `npx @google/design.md lint DESIGN.md` only when the user approves a network/install use.
- Keep DESIGN.md and PRODUCT.md concise. Link to components instead of pasting large code.

## 1. Locate or create

1. Find the app root (package.json, app entry, or the path the user names).
2. Look for existing `DESIGN.md`, `PRODUCT.md`, `design-tokens.*`, CSS variables, Tailwind theme, or a design-system folder.
3. **Ask** where the files should live when more than one package exists (for example monorepo). Default: project root of the UI package.

## 2. PRODUCT.md

1. If PRODUCT.md exists, update only the stale sections.
2. If missing, draft from `references/product-md-template.md`:
   - audience;
   - product goal and the primary job of the main surfaces;
   - voice and tone;
   - content rules (what never to invent; placeholder policy).
3. Pull facts from README, routes, copy in the UI, and the user. Leave `TBD` when unknown.
4. Show the draft summary in Portuguese (pt-BR) and confirm before writing when the product is ambiguous.

## 3. DESIGN.md

1. If DESIGN.md exists, diff it against the code. For each token that no longer matches, ask the user which source is correct (section 5, step 3) before you update either one.
2. If missing, draft from `references/design-md-template.md`:
   - YAML (or fenced yaml) tokens: colors, typography, spacing, radius, motion, key components;
   - prose sections in the template order: Overview, Colors, Typography, Layout, Elevation, Shapes, Motion, Voice, Components, Do's and Don'ts.
3. Every token needs a **value** and a **why** (one short line in prose or a comment next to the role). Use `TBD` until a real value is known. Do not fill the template with sample hex, fonts, or sizes that invent a look.
4. Extract from code when present:
   - CSS custom properties and Tailwind `theme` / `@theme`;
   - shared theme files, styled-system tokens, component libraries;
   - computed styles via Chrome DevTools MCP `get_css_styles` on a live page when the app runs.
5. Map roles, not only hex: background, surface, text, muted text, border, accent, danger, focus.
6. Align with a current `design-direction` lock when one exists in the session.

## 4. Write and verify

1. Write `PRODUCT.md` and `DESIGN.md` in the agreed paths.
2. Cross-check: accent roles match CTAs; type roles match heading/body usage; spacing scale matches layout.
3. Optionally, when the user agrees: `npx @google/design.md lint DESIGN.md` and fix structural issues the linter reports.
4. Tell the user, in Portuguese (pt-BR), what was created or changed, which values came from code, and which are TBD.
5. Point implementers at these files; point screenshot review at `design-review`.

## 5. Keep them alive

1. When a later UI change introduces a new token or retires one, update DESIGN.md in the same PR as the code.
2. When audience or voice changes, update PRODUCT.md before rewriting marketing copy.
3. If DESIGN.md and the code disagree, ask the user which source is correct, then update the other to match.
