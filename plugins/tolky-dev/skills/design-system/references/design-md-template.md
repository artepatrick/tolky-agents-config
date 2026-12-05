# DESIGN.md template

Copy into the target project as `DESIGN.md`. Fill every `TBD` with values from the brief, code, or the user. Keep section order. Tokens are normative; prose explains how to apply them. Do not leave sample hex, font names, or sizes that invent a look.

Source format ideas adapted from google-labs-code/design.md (Apache-2.0): https://github.com/google-labs-code/design.md — license https://github.com/google-labs-code/design.md/blob/main/LICENSE. Changes: rewritten and condensed.

```md
---
version: alpha
name: TBD
description: TBD
colors:
  background: TBD
  surface: TBD
  text: TBD
  text-muted: TBD
  border: TBD
  primary: TBD
  accent: TBD
  focus: TBD
  danger: TBD
typography:
  headline:
    fontFamily: TBD
    fontSize: TBD
    fontWeight: TBD
    lineHeight: TBD
  body:
    fontFamily: TBD
    fontSize: TBD
    fontWeight: TBD
    lineHeight: TBD
  label:
    fontFamily: TBD
    fontSize: TBD
    fontWeight: TBD
rounded:
  sm: TBD
  md: TBD
  lg: TBD
spacing:
  xs: TBD
  sm: TBD
  md: TBD
  lg: TBD
  xl: TBD
  2xl: TBD
motion:
  primary:
    duration: TBD
    timingFunction: TBD
components:
  button-primary:
    backgroundColor: TBD
    textColor: TBD
    rounded: TBD
    padding: TBD
---

## Overview

TBD — one paragraph: visual thesis and what must never change without a deliberate update.

## Colors

- **background:** TBD — why.
- **surface:** TBD — why.
- **text / text-muted:** TBD — why.
- **border:** TBD — why.
- **primary / accent:** TBD — roles (accent is CTA-only unless stated).
- **focus / danger:** TBD — why.

## Typography

- **headline:** family, scale, weight — why this voice.
- **body:** family, size, measure — why.
- **label:** when labels exist; avoid all-caps chrome unless deliberate.

## Layout

- Grid / max width / section rhythm — TBD.
- Alignment default — TBD.
- Breakpoints to check — TBD.

## Elevation & Depth

- Shadow policy — TBD.
- Border vs shadow — TBD.

## Shapes

- Radius scale and nesting rule — TBD.

## Motion & Micro-interaction

- One orchestrated moment or none — TBD.
- Honor `prefers-reduced-motion`.
- Prefer `transform` / `opacity` only when motion exists.

## Voice & Content Strategy

- Point to PRODUCT.md. No invented metrics or quotes.

## Components

- List only the primitives this product owns (button, input, nav, …) with token refs.
- Link to source files with `@path` when useful.

## Do's and Don'ts

- Do: follow token roles; one bold move; real content.
- Don't: purple default gradients; Inter-as-default; identical card grids; fake stats; emoji icons.
```
