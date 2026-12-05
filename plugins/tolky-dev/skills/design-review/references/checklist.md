# Design review checklist

Use during `design-review`. Mark each row pass / fail / skipped with evidence.

**Required** items block a clean verdict. **Recommended** items should be fixed when cheap. **Optional** items apply only when the surface matches (for example a marketing hero).

If the project has no `DESIGN.md`, skip section A and note the skip in the report. Offer `design-system` first.

Guideline ideas adapted from Vercel Web Interface Guidelines (MIT): https://vercel.com/design/guidelines — https://github.com/vercel-labs/web-interface-guidelines — license https://github.com/vercel-labs/web-interface-guidelines/blob/main/LICENSE. Changes: rewritten and condensed.

Anti-patterns: `../design-direction/references/anti-patterns.md`, relative to the `design-review` skill folder.

## Required

| ID | Check |
|---|---|
| C1 | Visible `:focus-visible` (or equivalent) on interactive elements; not obscured |
| C2 | Text/UI contrast adequate on backgrounds in the screenshots |
| C3 | `prefers-reduced-motion` honored (emulate and compare) |
| C4 | Tap targets adequate on 375px (about 44px where feasible; ≥ 24px hit area minimum) |
| C5 | No accidental horizontal overflow / useless scrollbars at 375–1440 |
| B6 | No fake stats, avatars, logos, or testimonials |

## Recommended

### A. Direction lock (skip entirely when DESIGN.md is missing)

| ID | Check |
|---|---|
| A1 | Page matches DESIGN.md color roles (accent not used as random decoration) |
| A2 | Typography matches DESIGN.md families and scale |
| A3 | Spacing / radius feel match DESIGN.md |
| A4 | Primary reference lock respected; no whole-layout clone of a secondary ref |
| A5 | At most one bold move; the rest is quiet |

### B. Anti-patterns (except B6, which is required)

| ID | Check |
|---|---|
| B1 | No default purple / cream-terracotta / acid-on-black tell unless brief asked |
| B2 | No Inter/Roboto/system-only default without reason |
| B3 | No all-caps eyebrow chrome on every heading |
| B4 | No identical decorative card grid |
| B5 | No emoji-as-icon feature rows |
| B7 | Hero treatment fits the surface (no lazy inset card hero on a full-bleed brief) |
| B8 | Motion is restrained; no per-section fade stack; no `transition: all` |
| B9 | Animations change `transform` and `opacity`, not `top`, `left`, `width`, or `height` |
| B10 | Icons come from one set with one stroke width |

### C. Extra quality

| ID | Check |
|---|---|
| C6 | Keyboard path works for primary flow (snapshot + Tab via `press_key` where practical; never type into forms) |
| C7 | Buttons and links have distinct hover, pressed, and focus states |
| C8 | Navigation marks the current page (`aria-current="page"` and a visible style) |
| C9 | No dead `href="#"` links; errors show inline with a recovery path, not in `window.alert()` |
| C10 | Skip-to-content link, a 404 page, and a way back from each step of a multi-step flow |

### D. Layout and content

| ID | Check |
|---|---|
| D2 | One job per section |
| D3 | Empty / error / loading states are usable when in scope |
| D4 | Images have dimensions or reserved space (no obvious CLS in review) |
| D5 | Copy is real or explicitly placeholder — never fake-finished |
| D6 | Favicon and basic meta tags present: `<title>`, `description`, `og:image` |

## Optional

| ID | Check |
|---|---|
| D1 | Marketing first viewport: brand + one headline + one support line + CTA group + one dominant visual |

## E. Widths captured

| Width | Before path | After path | Notes |
|---|---|---|---|
| 375 | | | absolute path outside repo |
| 768 | | | |
| 1280 | | | |
| 1440 | | | |

## Report stub (pt-BR)

Write this text in Portuguese (pt-BR):

```md
# Revisão visual

**Veredito:** …

## Resultados
| ID | Classe | Resultado | Evidência |
|---|---|---|---|
| … | required/recommended/optional | pass/fail/skipped | … |

## Prints
- Antes: …
- Depois: … (só se houve correção)

## Rodadas de correção
1. … (ou: sem correções — só relatório)

## Fora de escopo / restante
…
```
