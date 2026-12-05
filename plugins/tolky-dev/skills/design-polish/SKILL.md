---
name: design-polish
description: >-
  Fixes an existing screen that looks AI-generated. It renders the screen,
  audits it against the anti-pattern list, writes a direction for approval,
  fixes it in nine ordered passes, and hands off to design-review. Use it
  when the user says "tira a cara de IA", "unslop", "polir essa tela",
  "essa tela parece IA", "deixa essa tela menos genérica", or wants to clean
  a vibecoded UI. It changes the screen; for a report only, use
  design-review.
---

# Design polish

Take a screen that reads as AI-made and give it a character of its own. The product does not change: its features, its content and the order of its sections stay. The change is that each size, color, word and image is now a decision.

Removing the tells is half the job. A tidy screen that any product could wear is only a newer template, so the run ends when the screen belongs to this product.

The main idea: a generic screen puts color and effects on the chrome (backgrounds, buttons, borders, labels). A crafted screen keeps the chrome calm and spends rich color and detail on one or two Momentos of content.

Source ideas adapted (not copied wholesale):
- unslop (CC BY 4.0) by Damir Sokolovsky: https://github.com/heydamir/unslop, license https://github.com/heydamir/unslop/blob/main/LICENSE. Changes: the levels and the order of the nine passes come from unslop `skills/unslop/SKILL.md`. The direction uses the brief lines of `design-direction`. The text is rewritten and condensed. The approval stop is adapted from the unslop steps. The data rule and the design-doc step are new.

Files:
- Anti-patterns (the audit list): `../design-direction/references/anti-patterns.md`, relative to this skill folder. The `design-direction` skill is the sibling folder in the `skills/` folder of this plugin (`${CLAUDE_PLUGIN_ROOT}/skills/design-direction`).
- Token values for every pass: `references/tokens.md`.

Language: these instructions are in English. Write the audit, the direction, the questions and the report for the user in Portuguese (pt-BR).

## Limits (read first)

- **NEVER edit before the user approves the audit and the direction.** Skip the wait only when the user already said "pode aplicar direto" or the same in other words.
- **NEVER invent claims, data, features, logos or testimonials.** Ask about each claim that you cannot check, and list it in the report.
- **Keep the product.** Its features, content and section order stay, unless the user asks for more. Meaningless content (lorem, `[X]`) changes only to real content from the user or the project. Otherwise it stays an explicit placeholder ("Data", pass 4).
- **No trend swaps.** Removed decoration does not come back as other decoration (glass, grain, noise, neon, bento grids).
- **Keep the name and a real logo.** Redraw a logo only when the logo itself is a tell (a sparkle in a gradient tile). The new logo is the wordmark alone, or one flat glyph in one solid color.
- **Browser limits:** follow the limits of `design-review` (`../design-review/SKILL.md`, "Limits"). Use the Chrome DevTools MCP, no `evaluate_script`, no typing into forms, no Playwright MCP. Save screenshots with an absolute path outside the project repo.
- **No paid image generation in this skill.** Build visuals in code, or leave a slot and write the image prompt in the report.
- At most three renders per run. The hand-off to `design-review` does not count.

## Steps

1. **Look at the screen.** Find the files that render it, and render it in the browser at 1440 and 375 px.
   - Read `DESIGN.md` and `PRODUCT.md` when the project has them. They hold the existing brand and voice.
   - A live link with no code: ask for the code or the repo.
   - Still no code (only a link or a screenshot): audit what you see, and write no file. The rebuild goes into the direction (step 4) and starts only after approval.
2. **Audit.** Read `../design-direction/references/anti-patterns.md`, and write one line for each sign that you find, with its place (`file:line` or the screen region).
   - Right-to-left screens (Arabic, Persian, Urdu, Hebrew): check the direction first. Look at `dir` and `lang` on the root, logical properties (`ms-*`, `me-*`, `text-start`) and a mirrored layout. Also check flipped directional icons, a single digit system, and zero letter spacing on Arabic.
3. **Decide the level.** Read the audit honestly, and choose one level.
   - **Pesado** (signs in color, type, icons and copy alike): all nine passes.
   - **Leve** (a designed screen with a few signs): fix only the audit findings. The direction comes from the existing brand (`DESIGN.md` and `PRODUCT.md` when present), and its palette, type, layout and visual stay. Larger ideas go into the report as suggestions.
   - **Nenhum**: say it directly, and offer at most three small refinements with exact values. Apply them only after the user agrees, then stop.
4. **Write the direction** in the brief lines of `design-direction` ("1. Brief"), one short line each: Assunto, Público, Tom, Mundo, Momentos, Assinatura.
   - Base them on `DESIGN.md` and `PRODUCT.md` when present, and on what the page says the product does. A trend is never the source.
   - A changed token of `DESIGN.md` is part of the direction: give its old and its new value.
   - Name the sample data that a preview will use when the user and the fixtures give none ("Data", pass 4).
   - Keep a real brand: a logo file, a color, a typeface that is not a tell. A violet-to-blue gradient, sparkles and glow are not brand unless the user says so.
   - No code: say that you will rebuild the page as one static HTML file, close to the original, in a folder that the user names. The user hands this redesign in code to the owner of the real site.
5. **STOP for approval.** Show the audit, the level and the direction in pt-BR, and wait for the user's answer before any edit.
6. **Apply the nine passes in order.** Complete one pass on the whole screen before you start the next ("The nine passes").
   - No code: first build the approved static HTML rebuild, and run the passes on it.
   - When almost every line changes, plan all nine passes, then write the new screen once with every pass in it.
7. **Check** the screen against the checklist at the end of this file, and render it again.
8. **Compare** the new render with the audit lines, and fix each sign that remains.
9. **Update the design docs.** When a token changed, offer `design-system` to update or create `DESIGN.md` in the same change, because `design-review` checks the screen against it.
10. **Hand off to `design-review`.** It takes screenshots at 375, 768, 1280 and 1440 px and scores the quality floor.
11. **Report** in pt-BR: the level, the direction, a few lines for each pass, the claims that the user must confirm, and any image prompt.
    - No code: say that the result is a redesign in code for the owner of the real site.

The source also makes a video that tells the story of the changes, and images with a paid image tool. This skill leaves both out: offer them only as possible next steps.

## The nine passes

The order is deliberate. Rhythm first: once the spacing is right, every other problem looks different. Words before type and layout: the length of a headline sets its size and its place. Visuals and motion last: they must suit a screen that already works without them. `references/tokens.md` has the exact values.

### 1. Spacing

- Margins, paddings, gaps and fixed heights are multiples of 4. Inside a small control, a 2 px nudge is fine.
- Equal things get equal sizes: one row height and one gap for each list, one padding for each row of cards.
- Spacing shows what belongs together: small gaps inside a group, larger gaps between groups.
- Alignment: icons share one column, labels share one line, and numbers share one right-aligned column.
- Denser areas get less padding: about 16 for compact panels, 20 to 24 for cards, 24 to 32 at the page edges.
- The navigation is the densest area. Its rows are 32 to 36 tall, 4 apart, and a section label gets 24 above and 8 below. Measure the sidebar when the pass ends.
- Swap one-off values such as `mt-[13px]` for a step of the scale.

### 2. Color

- A single neutral ramp, tinted toward the Mundo, gives the background, the surfaces, the borders and the text.
- In apps and dashboards the surfaces stay neutral (graphite, or a ramp as grey). There the Mundo shows in the accent, the charts and the Momentos. Landing pages may tint their surfaces more.
- Text has three roles: primary, secondary and muted.
- The chrome has one accent, and it is rare: the primary action, the selection, the one figure that matters.
- A Momento may use rich color, as long as each color carries a meaning.
- A real brand color turns into the accent and stays off the surfaces. Without one, the Mundo gives the accent.
- Text on the accent, and the accent as text, reach 4.5:1.
- Positive and negative colors carry meaning only, toned to fit the palette.
- Take out hue gradients, gradient text, colored glows and shadows, color washes and neon borders.
- Borders are hairlines (the primary text color at 6 to 10% opacity). The edge of an input or another control keeps 3:1 against its surface.
- Muted text, and positive or negative text, reach 4.5:1 on each surface where they appear.
- Depth: dark themes use surface steps and hairlines, and light themes use small, soft, neutral shadows.

### 3. Icons

- Replace each emoji that acts as an icon or decorates a label. Use a line icon from one set: the set of the project, or lucide.
- Every icon has one size (16 or 18 px) and one stroke (1.5).
- An icon takes the color of the text role next to it, not a color of its own.
- Each row gives the icon the same box width and the same gap of 8 to its label.
- Remove icons that say nothing. When a category needs a color, give it a small status dot.

### 4. Copy

- A headline tells who the product serves and what it does for them, with facts that the page already states.
- Interface text has no exclamation marks.
- No greeting as the headline. The title names the context: the page, or the period (`Outubro de 2026`).
- Labels stay short: `Buscar`, not `Busque qualquer coisa...`.
- Every change names its reference: `+12% vs mês passado`.
- Short strings (headlines, labels, buttons, captions) have no final period. Paragraphs of more than one sentence keep theirs.
- No hype words (supercharge, seamless, unlock, magic, revolucione, potencialize), and "com IA" is not on everything.
- A claim that you cannot check (`10x mais rápido`, `10.000+ times`) goes to the user as a question. When it is real, make it quiet and specific. When it is not, remove it.
- Data: figures inside a product preview (a chart, a table, a list) come from the user or from the project's fixtures or seed. With neither, and only when the approved direction names them, use sample values, label the preview as sample (`Dados de exemplo`), and list them in the report. Copy, statistics, prices, customer names and claims are never sample data. A new one with no confirmed value is an explicit placeholder (`[preço]`) until the user gives the real value. An existing one under question keeps its original text until the user answers (see "Errors and recovery").
- Badges such as `PRO`, `New ✨` or `Beta 🚀` leave, unless the product needs them. Then they become quiet text.

### 5. Type

- The Tom of the direction picks the type, from the families in `references/tokens.md`. A real brand font stays.
- The interface uses one family and at most one partner: a display face for large headlines, or a mono for figures and counts. Mono on every meta row is a tell (anti-patterns).
- Use few sizes, all from the scale. Text sits at 400 and 500, 600 is for rare emphasis, and no heading goes to 700 or more. No gradient text.
- Size and color make the hierarchy. Weight does not.
- Use sentence case: a wide-tracked `NAVIGATION` turns into `Navegação`.
- Text under 16 px has no negative letter spacing. Only display text is tracked tight.
- Figures use `tabular-nums`, in one format for the whole screen.
- Emphasis never uses italic.

### 6. Layout

- Sections and their order stay. Within a section, alignment and proportions can move.
- An app keeps app proportions: a shell as high as the viewport, a sidebar of 240 to 280, fluid content capped near 1440 to 1600. An app never shrinks into a narrow centered column.
- A landing hero is an asymmetric split (half or more of the width for the visual), or text above a large product view. A stacked, centered hero fits only a short hero with no visual.
- An existing full-bleed hero stays full-bleed. Only its type, copy and actions change.
- In a split, center the text block vertically against the visual. When the visual is much taller, crop the visual instead of pushing the text down.
- Long headlines are left-aligned. Only one or two short lines may be centered.
- The hero keeps one primary action and at most one secondary action. Everything else moves out of it.
- The navigation is calm: the logo, the links that exist, one button. "Entrar" is a quiet text link.
- The first screen fills the viewport, with no dead empty band.
- On a small screen, content stacks in reading order, with the visual after the actions. A dense preview becomes simpler instead of smaller, and text stays at 11 px or more.

### 7. Details

- Radius follows size: controls 8 to 10, cards 12 to 16, panels 14 to 20, and not everything is a pill. A nested corner is the outer radius minus the padding, with 4 as the minimum.
- Counts and meta are quiet muted text, not glowing pills. Shortcuts are small keycaps.
- Charts get a muted grid and muted labels. The main chart is clearly the largest block, and other data blocks are smaller and of a different kind (a ranked list, a short table).
- Each chart gives the accent to the one thing that matters, and neutral steps to the other series.
- A stat card holds a label, a large figure and a change with its reference. No sparklines, tallies or icons as filler.
- Mix the sizes: a row of compact stats over one wide chart, or a wide chart beside a narrow list.
- Match the chart to the data. A trend is a line and a comparison is bars; a share is one stacked bar and a goal is a progress bar.
- An active item is one surface step away from its neighbours, with a hairline, instead of a glowing gradient.
- Hover and focus states exist, use colors of the palette, and show a clear focus ring.
- The logo is the product name in the main family, with a simple mark when the product has one.
- The Assinatura shows only in the places where it belongs.

### 8. Visuals

- Take out decorative filler: glossy blobs, orbs, nebulas, floating cubes, glowing grids, brains and robots.
- App screens and dashboards rarely need images. Their Momentos come from the product itself: a carefully drawn chart, well-set figures, real content, a live status.
- When the product handles a physical object (a payment card in a finance app), build it in code with real-looking materials.
- A landing hero shows something true: a preview in code of what the page already promises. Build it with the components of the project, and with data that follows "Data" in pass 4. A preview of what the copy claims does not invent a feature.
- The preview holds a Momento, not only a plain card.
- When a scene needs an image tool, leave an empty slot of the exact size: a plain surface, the layout radius, no text. The image prompt goes into the report, never onto the page.
- An existing image blends in: a matched background, soft masked edges, a real `alt`, fixed dimensions.

### 9. Motion

- Motion with no purpose goes: shimmer, breathing glows, floating elements, parallax, and `animate-pulse` or `animate-ping` on something that is not live.
- Hover and transition excess goes too: `transition-all`, springy bounces, `hover:scale` on cards, and a hover that shifts an element by more than a few pixels.
- Keep motion that tells the user something. Examples: a hover color change, a slight scale on press, a menu that fades in, a figure that counts up.
- Name the properties that you transition (`transition-colors`, `transition-[transform,opacity]`). Width, height, top, left, margins and large blurs never animate.
- Use one easing curve and a few durations for the whole screen (`references/tokens.md`).
- On load, at most one entrance: the main content fades and rises a little, with a short stagger.
- Honor `prefers-reduced-motion`.

## Checklist

- [ ] Direction: written, approved, and followed by every pass
- [ ] Spacing: all values on the 4 px scale; equal items share one size; icons, labels and figures each align in a column
- [ ] Color: one tinted ramp with three text roles and one accent; muted and semantic text at 4.5:1; control edges at 3:1
- [ ] Color: the chrome has zero glow, colored shadow, blob, gradient text or gradient from one hue to another
- [ ] Icons: zero emoji; a single set, size and stroke
- [ ] Copy: no `!`, no final period on short strings, no greeting title, every claim confirmed by the user
- [ ] Copy: preview data real or labeled as sample; new claims real or explicit placeholders; questioned claims unchanged
- [ ] Type: fits the Tom; weights 400 to 600; sentence case; no italic; no tight tracking under 16 px
- [ ] Figures: tabular, in one format
- [ ] Layout: one primary action in the hero; no dead empty band on the first screen
- [ ] Details: nested radii add up and buttons use the control radius; table header, selection and keyboard focus look different
- [ ] Visuals: no filler; the hero shows a product preview with a Momento, or an empty slot of the exact size and no text
- [ ] Motion: nothing loops or bounces; one easing curve; no layout property animates
- [ ] Template test: put the name of another product on the screen; it must no longer fit

## Errors and recovery

| Problem | Action |
|---|---|
| The app does not start, or the page needs a login | Ask the user to start the app or to log in. Never stop a process that you did not start. |
| The Chrome DevTools MCP is not available | Tell the user. Audit from the code only, and say in the report that no render ran. |
| The user does not approve the direction | Rewrite the direction from the answer and stop again. Do not edit. |
| A claim or number cannot be checked | Keep the original text unchanged and list it in the report as a question for the user. Remove it only when the user says that it is not real. |
| A sign is still there after the check | Fix it, within the limit of three renders. List the rest in the report. |
