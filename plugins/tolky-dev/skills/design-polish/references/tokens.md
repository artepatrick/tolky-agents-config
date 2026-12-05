# Tokens for the nine passes

Starting values for each pass of `design-polish`. When the project already has a good system (a `DESIGN.md`, a token file), keep its values and fix only how they are used. These values are starting points, not a house style: the direction can move them.

Source ideas adapted (not copied wholesale):
- unslop (CC BY 4.0) by Damir Sokolovsky: https://github.com/heydamir/unslop, license https://github.com/heydamir/unslop/blob/main/LICENSE. Changes: most values come from unslop, and some text colors are darker to reach WCAG contrast. The text is rewritten and condensed, and the tables have a new shape.

## Spacing

The scale has 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96 and 128. Other multiples of 4 (28, 104) also work.

- Padding inside a control: 4 to 12.
- Gap between items of one group, such as list rows: 4 to 8.
- 12 to 24 separates two groups: a label from its list, or one card from the next.
- Gap between sections: 32 to 64 in an app, 80 to 128 on a landing page.
- A row is 36 tall by default, 32 in a compact list, and 40 to 44 where people tap.
- From the navigation to a stacked hero headline: 96 to 128 on desktop, 48 to 64 on mobile.

## App layout

- The sidebar is 240 to 280 wide. The content is fluid, with page padding of 24 to 32, and stops growing near 1440 to 1600.
- Give a top bar or a page header a height of 56 to 64.
- Navigation rows are 32 to 36 tall and 4 apart. A section label gets 24 above it and 8 below it.
- Stat cards in one row have one shared height. On desktop, a row holds 3 or 4 compact cards.
- The main chart takes two thirds of the content width or more, with a height of 280 to 360. A data block beside it is a narrower list or table.

## Neutral ramps

Use graphite, or another ramp that is just as grey, for every surface of an app or a dashboard. A landing page takes the ramp whose tint fits the Mundo. Warm suits paper, wood, food, craft and human products. Ink suits night, sky, water and technical products. A warm ramp must not turn into the tell of cream, serif display and terracotta (anti-patterns).

Each row is one ramp in one theme. "Raised" is the surface of an active row or an input. A light theme has no deepest surface.

| Ramp and theme | Deepest | Page | Card | Raised | Primary text | Secondary text | Muted text and icons |
|---|---|---|---|---|---|---|---|
| Graphite, dark | `#0f0f10` | `#141415` | `#19191b` | `#232325` | `#ededed` | `#a1a1a6` | `#8c8c92` |
| Warm, dark | `#12110f` | `#161513` | `#1c1a18` | `#262421` | `#efe9de` | `#aaa398` | `#928c82` |
| Ink, dark | `#07080d` | `#0b0d14` | `#11141c` | `#1a1e28` | `#eef0f5` | `#a3a9b8` | `#838ca0` |
| Graphite, light | — | `#fafafa` | `#ffffff` | `#f4f4f5` | `#171717` | `#525252` | `#696969` |
| Warm, light | — | `#f7f4ee` | `#fdfbf7` | `#efe9df` | `#1f1b16` | `#5e554a` | `#6b6357` |
| Ink, light | — | `#f5f7fa` | `#ffffff` | `#eceff4` | `#111827` | `#4b5565` | `#5f687b` |

- Hairline: the primary text color at 6 to 10% opacity (8% by default), for dividers and card edges.
- The boundary of an input or another control keeps 3:1 against its surface (WCAG 1.4.11). A hairline is too faint there: use a stronger border, or a fill that differs enough from the surface.
- Muted text is for meta and captions only, at least 4.5:1 on every surface where it sits. Body text uses primary or secondary.
- Semantic colors: positive `#4cc38a` on dark and `#13763a` on light; negative `#ef5a5f` on dark and `#b91c1c` on light. Used as text (`+12% vs mês passado`), they meet the same 4.5:1 floor on every surface of the ramp.
- Every text value in this table reaches 4.5:1 on each surface of its row. Check again after you move a value.

## Accent

- A real brand color stays. A glow gradient from violet to blue, or between any two hues, is not a brand color unless the user says so.
- With no brand color, the Mundo gives the accent. Warm worlds take amber, coral or ember; cool worlds take cobalt, teal or sky blue; natural worlds take moss or sage. Avoid the purple and indigo family unless the brand is purple.
- Text on the accent reaches 4.5:1. If it does not, darken the accent or put dark text on it.
- Keep the accent to a small share of the screen. It marks the primary action, the selection and one key figure.

## Buttons

- Height: 44 to 48 in a hero, 32 to 36 in the navigation. Side padding: 16 to 20.
- A primary button on dark is the accent, or an off-white of the ramp with dark text. On light, it is the accent, or a primary-text fill with white text.
- A secondary button uses the raised surface, a hairline edge and the primary text color.
- On a dark theme, a button may get a soft top highlight (`inset 0 1px 0 rgba(255,255,255,0.12)`) in place of a glow.

## Type families

The Tom of the direction picks the family. All the families below are free. A real brand font stays.

- **Precise, technical or calm Tom:** Geist, IBM Plex Sans, or Inter as a deliberate choice, not a default. A partner, for figures and counts only: Geist Mono, IBM Plex Mono or JetBrains Mono.
- **Warm, friendly or human Tom:** Instrument Sans, DM Sans or Figtree. A partner, for the hero headline only: Instrument Serif or Newsreader.
- **Editorial or crafted Tom:** Inter or Instrument Sans for the interface. A partner for headlines: Newsreader, Instrument Serif or Fraunces.
- **Playful or bold Tom:** Space Grotesk or Bricolage Grotesque, with no partner or a mono for figures.

Use a display serif only for large headlines, never for a label or a button. Arabic, Persian and Hebrew need a family drawn for the script, with real weights: IBM Plex Sans Arabic, Noto Sans Arabic, Readex Pro, Vazirmatn or Noto Sans Hebrew. Set their letter spacing to 0, and their body line height to 1.6 to 1.8.

## Type scale

Each item gives the size, the line height and the weight, in that order.

- **Text tier.** Meta, small labels and counts: 12, 16, 400. Captions and secondary text: 13 to 14, 20, 400. Body and navigation items: 14 to 15, 20 to 22, 400 to 500.
- **Brand and support.** The logo wordmark: 16 to 18, 1, 500 to 600. The hero subhead: 18 to 20, 28 to 30, 400, in the secondary color, no wider than 36rem.
- **Figures.** Numbers on stat cards: 28 to 32, 1, 500, with tabular figures.
- **Display tier.** A page title: 28 to 36, 1.15, 400 to 500. A hero headline: 56 to 72 on desktop and 36 to 44 on mobile, 1.02 to 1.08, 400 to 500.

Letter spacing (Latin scripts only): 0 below 16 px, or up to 0.01em on small muted text. Text of 40 px or more may go down to -0.02em, and text of 56 px or more down to -0.03em.

## Radius

Radius grows with the element. Keycaps, tags and small buttons take 4 to 6; rows, inputs and buttons take 8 to 10; cards take 12 to 16; panels and windows take 14 to 20.

For a corner inside a container, subtract the padding from the outer radius, and never go under 4. For example, a card with a 16 px radius and 8 px of padding holds items with an 8 px radius.

## Icons

Use lucide or the set of the project, at 16 or 18 px with a 1.5 stroke. Give each icon the color of the muted or secondary text role, and leave 8 between the icon and its label.

## Depth

- Dark theme: the surface steps and a hairline give depth. An active row may add the top highlight `inset 0 1px 0 rgba(255,255,255,0.12)`.
- Light theme: small, soft shadows tinted toward the ramp. For example, `0 1px 2px` at 5% of the darkest ramp color for small elements, and `0 8px 24px` at 6% for floating elements.

## Motion

Use the curve `cubic-bezier(0.22, 1, 0.36, 1)` for every transition.

- Durations: 120 to 180 ms for hover, press and toggles. 160 to 220 ms for menus, popovers and tooltips. 300 to 500 ms for entrances, sheets and layout changes.
- Stagger: 40 to 60 ms from one item to the next, for six items at most.
- An entrance rises 6 to 12 px. A press scales to 0.97 or 0.98.
- Animate only these properties: color, background, border, opacity and transform.
