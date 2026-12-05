# Anti-patterns (AI visual tells)

Use this list in pass 2 of `design-direction`, in the audit of `design-polish`, and again in `design-review`. A pattern on this list is fine only when the brief explicitly asks for it. A line with `→` gives the sign and then its fix.

Source ideas adapted (not copied wholesale). Changes: rewritten and condensed.
- Anthropic `frontend-design` skill (Apache-2.0): https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md — license https://github.com/anthropics/skills/blob/main/skills/frontend-design/LICENSE.txt
- Anthropic article "Improving frontend design through skills" (no code license; cited as method): https://claude.com/resources/articles/improving-frontend-design-through-skills
- Hallmark (MIT): https://github.com/Nutlope/hallmark — license https://github.com/Nutlope/hallmark/blob/main/LICENSE
- Taste Skill (MIT): https://github.com/Leonxlnx/taste-skill (including its `redesign-skill`) — license https://github.com/Leonxlnx/taste-skill/blob/main/LICENSE
- unslop (CC BY 4.0) by Damir Sokolovsky: https://github.com/heydamir/unslop, license https://github.com/heydamir/unslop/blob/main/LICENSE. Changes: the "sign → fix" lines that come from unslop `skills/unslop/references/signs.md` are adapted and rewritten in our own words. Each one explains the rule in a new way (why it hurts, how to spot it, what to do). Most examples are ours; a few stay from the source (the accent shadow, the five lavenders, the `PRO` / `New` / `Beta` badges).

## Color and atmosphere

- Purple-on-white or purple-to-indigo gradient themes as the default "AI product" look.
- Warm cream background near `#F4F1EA` with a high-contrast serif display and a terracotta / warm-clay accent near `#D97757`. A warm neutral ramp is fine when the "Mundo" of the brief asks for it; the default trio of cream, serif display and terracotta is the tell.
- Near-black background with a single acid-green or vermilion accent used everywhere.
- Decorative gradient washes behind every section.
- Flat single-color page with no atmosphere when the brief calls for place or product context.
- Tint-black stand-ins (`#0B0B0B`, `#111`) used as if they were a designed neutral: one near-black with no ramp → a stepped neutral ramp (deepest surface, page, card, raised) with hairlines.
- More than one accent color competing on the same screen.
- Warm grays and cool grays mixed in the same interface.
- One stray dark section in a light page (or one light section in a dark page) with no reason in the brief.
- Generic pure-black low-opacity shadows on every element → small, soft shadows tinted toward the neutral ramp; on dark themes, depth from surface steps and hairlines instead.
- A halo of accent color around cards, buttons or emoji (`shadow-[0_0_20px_rgba(139,92,246,0.5)]`, `drop-shadow`) makes height look like light leaking out → show elevation with a surface step and a hairline, never with colored light.
- Cards dressed as frosted glass (a white inner highlight plus a tinted shadow) add depth that means nothing → let the card stand out only through its surface layer and a thin edge.
- Text whose color changes along its length (a gradient on a heading, a figure or the logo) breaks the ink that the eye follows → set every letter in one flat color, normally the primary text role.
- A gradient from one hue to another on a surface or button → one neutral surface. A small tone shift inside one neutral (an active row from `#2b2b2b` to `#1f1f1f`) is fine.
- Soft blobs of color or radial glows painted under the content pull the eye away from the words on top → keep the reading area on a clean surface.
- Edges that glow in a bright hue (neon outlines) treat every border as important → split edges by job: a decorative divider is faint (the primary text color at 6 to 10% opacity), while the edge of an input or another control stays strong enough for 3:1 against its surface.
- Text colors picked as close tints of one hue (five shades of lavender) give the reader no clue about rank → rank each text first, then give it one of three roles (primary, secondary, muted) from a neutral ramp.
- When every element gets emphasis, the eye has nowhere to start → choose one visual priority per screen for the accent (one or two uses), and tone down the rest.
- Accent with text on it below 4.5:1 contrast → a darker accent, or dark text on it.

## Typography

- Inter, Roboto, Arial, or system-ui as the only face with no brief reason.
- One default stack swapped for another default (for example Space Grotesk everywhere) without a role plan.
- Labels in capitals with wide letter spacing (an eyebrow over every heading, a sidebar group such as `MENU`, a card caption such as `TOTAL DUE`) are slow to scan, because every letter has the same height → write them in sentence case with normal spacing.
- Accenting a single word in a headline (italic, bold, or a different color) as decoration.
- Monospace on every small label or meta row. Mono is fine only for figures, counts or code when the type plan names that role.
- Meta strings joined with middle dots (`A · B · C`) or `WORD — fragment` with a spaced em dash as chrome.
- Body paragraphs wider than about 65 characters per line (no `max-width` in `ch`).
- Prices, tables, or counters without `font-variant-numeric: tabular-nums`, so the digits shift between rows.
- Figures with different precision on one screen (`R$ 1.200` beside `R$ 980,50`, a stray leading zero such as `07`) are hard to compare → choose one number format for the whole screen (decimals, separators), align each data column, and use tabular figures.
- A single orphan word on the last line of a heading; use `text-wrap: balance` for headings and `text-wrap: pretty` for body.
- Headings at weight 700 to 900, or only weights 400 and 700 on the screen → 400 and 500 (600 for rare emphasis), hierarchy from size and color.
- Sizes and weights with no plan behind them, a new one for each block → give each content role (title, body, meta, figure) a level first, then map the levels to a few sizes of the scale, with weights 400 and 500 (600 only for rare emphasis).
- Negative letter spacing on text under 16px → 0, or slightly positive for small muted text. Tight tracking only on display text from 40px.
- Italic as the way to stress a word competes with the hierarchy and is hard to read in small UI text → pick one emphasis tool that fits the hierarchy, such as a stronger color or a larger size.
- Title Case On Every Heading; prefer sentence case unless the brand voice asks for title case.

## Icons

- Emoji that stand in for interface icons (on features, steps, navigation, status, or as label decoration: 🏠 🚀 💰 ⚠️ 🔥) mix decorative characters into the controls → use a pictogram from one line icon set where it has a function, and nothing elsewhere.
- A decorative emoji beside a value (`42 🎟️`) adds noise exactly where the eye reads the number → show the bare number, and put the unit in its label.
- Every symbol needs a concrete job; ✨ beside each AI feature is the usual case of a symbol with none → delete it, and keep an icon only where it tells the user something.
- Icons in mixed sizes, stroke widths and colors look assembled from several kits → pick one library and set its size (16 or 18 px), stroke (1.5) and color (the text role) once, in a shared component.
- Icons that drift left or right from row to row break the vertical line that the eye scans → reserve a fixed-width column for icons, and start every label at the next column with the same gap.

## Spacing

- One-off pixel values that no token explains (`pt-[11px]`, `gap-[5px]`, `w-[37px]`) are guesses that break the 4 px rhythm → replace each one with the nearest existing spacing token (a 2 px nudge inside a small control is fine).
- Rows of one list that differ in height or spacing show that each row was built by hand → define the row once as a component, and reuse its height and gap for every row.
- Distance tells the reader what belongs together; a group that sits nearer to the next group than to its own items pairs the wrong things → shrink the gaps inside each group and widen the gaps between groups.
- Cards that play the same role but carry different inner padding look unfinished → give equivalent cards the same padding token.
- An uneven cadence between sections (a large empty band above one, too little room below it) makes the page look broken → review the spacing of all sections together, and correct the gaps that are out of proportion.

## Layout and components

- Identical card grids: same radius, same soft grey shadow (`rgba(0,0,0,.1)`), same padding, same icon+title+text block.
- A grid of equal cards that each repeat one chart or one layout gives every number the same weight → give the main information the most area (one large chart), shrink the secondary summaries into small stat cards, and vary the widths.
- Numbered markers `01 / 02 / 03` when the content is not a real sequence.
- Centered-everything: hero, body, and lists all center-aligned with no hierarchy.
- Inset hero image in a rounded media card, side panel, tiled collage, or floating image block on a marketing surface that needs a full-bleed hero.
- Cards in the hero, or cards used only as decoration (border/shadow/radius that add no interaction or meaning).
- Sticky promo chips, floating badges, or callout stickers on top of hero media.
- A pill above the hero headline (`✨ New: version 3 is here`) fights the headline for the first look → drop it; when the news is real, show it as a quiet secondary text link away from the headline.
- Three or more buttons in the hero, or a pile of chips and avatars below them, split the first decision of the visitor → name the main decision of the hero, and keep one primary action, at most one secondary action, and nothing else that pulls away.
- Stat strips, pill clusters, icon rows, and "this week" callouts crowding the first viewport.
- `height: 100vh` on a full-screen section instead of `min-height: 100dvh`, so mobile browser bars cut the content.
- No max-width container, so text and grids stretch edge to edge on wide screens.
- Side-by-side cards whose CTAs sit at different heights because the content above them has different lengths.
- Shared elements (title, price, feature list) that do not line up across side-by-side columns.
- One radius on every element, so inner corners do not nest in their container (inner radius = outer radius − padding).
- A pill shape on everything (search field, buttons, cards) erases the difference between a control and a container → let the radius follow the size (controls 8–10, cards 12–16, panels 14–20), and nest inner corners.
- One glowing pill used alike for counts, plans, shortcuts and status hides what each one is → show each by its function: a count or a status as quiet text, a shortcut as a small keycap.
- Badges such as `PRO`, `New ✨` or `Beta 🚀` scattered over many items stop meaning anything → keep a badge only when it helps the user decide something, as one quiet text badge, and remove the rest.
- A logo that depends on effects (a gradient tile with a sparkle, a gradient wordmark, a glossy orb or a glowing dot) falls apart in one ink and at a small size → test the mark in one color at favicon size; what survives is the product name as text, plus a flat glyph in one solid color.

## Charts and data

- Chart chrome that carries no data (a rainbow of colors inside one series, glowing or pill-shaped bars, day labels in capitals) buries the values → remove what is not data, and set a clear order: at most two series, a muted grid and muted labels, one highlight color.
- Decide first which value the reader must find; a chart where every series is a tint of the accent never answers that → draw the series in grey steps, and keep the accent for that one value.
- A stat card answers one numeric question; sparklines, tallies or mini bars added to every card are decoration → keep the label, the figure and its change, and nothing more.
- Two charts of the same size and kind side by side → one main chart, and a smaller block of another kind (a ranked list, a short table).
- A chart type that does not fit the data → a line for a trend, bars for a comparison, one stacked bar or a list with bars for a share, a progress bar for one goal.

## Visuals

- A hero visual of glossy 3D shapes (blobs, orbs, liquid chrome, floating cubes, a purple nebula) has no link to the work that the product does → show the product itself, or one concrete metaphor for its job.
- AI drawn as abstract technology (robots, glowing brains, circuit lines, holograms) says nothing about the feature → remove it, or show a real output of the feature.
- Words, buttons or a logo drawn inside a bitmap cannot be selected, translated or read by a screen reader → put text and controls in the page markup, and keep the image free of text.
- An image whose border shows a hard line, or a black that differs from the page, looks pasted on → check the join with the surface along the whole border: match the background, and soften the edges with a mask.
- Each image must answer a question for the reader, and illustrations on every section usually answer none → keep the visual that adds meaning, often only the one in the hero, and remove the others.

## Motion and chrome

- Every section or card animating in on scroll, often from different sides, makes the page perform instead of present → treat the entrance as one presentation of the main content: at most one short fade and rise on load, with a small stagger.
- Hover lift/shadow or `hover:scale` on every card.
- `transition: all` (`transition-all`) → name the properties: color, background, border, opacity, transform.
- A status animation must match a live activity; a pulse, a ping (`animate-pulse`, `animate-ping`) or a breathing glow where nothing is happening sends a false signal → turn it off, and run it only while the activity lasts.
- Controls that spring past their end point and bounce back (spring physics, overshoot) feel loose in simple UI → move them straight to the final state on one ease-out curve.
- Animating the geometry of a box (`width`, `height`, `top`, `left`, margins) makes the browser place its neighbours again on every frame → animate `transform` and `opacity` instead.
- Content that drifts against the scroll or floats while the page moves (parallax) loses its link to the page flow → remove the decorative scroll motion; content moves only with the scroll itself (a fixed menu with no motion is fine).
- Autoplaying motion that ignores `prefers-reduced-motion`.
- Arrow `→` appended to every link and button label.

## Content honesty

- Fake statistics, logos, avatars, or testimonials.
- Social proof with no source (`Used by 3,000 clinics`, a row of avatar dots, five stars) → first get the evidence for each claim: ask the user, and keep the text unchanged until the answer. A real claim becomes quiet and specific; a claim that is not real goes.
- Invented company facts, pricing, or customer names.
- Lorem that pretends to be real copy in a review screenshot.
- Fake-looking data inside a product preview (`$123,456`, `[X]` in a chart or a table) → data from the user or from the project's fixtures; with neither, sample values that the preview labels as sample. Copy, statistics, prices, customer names and claims are never sample data. A new one with no confirmed value stays an explicit placeholder until the user gives the real value; an existing one under question keeps its original text until the user answers.
- Clever empty errors with no recovery path.
- AI copy clichés: "Elevate", "Seamless", "Unleash", "Next-gen", "Delve", "Supercharge", "Unlock", "Magic", "AI-powered" on everything, and in Portuguese "Revolucione", "Potencialize".
- Exclamation marks in interface text, success messages and "Oops!" errors; say what happened and what to do next.
- A greeting as the page title (`Hi again 👋`, `Bom dia, Rita! ☀️`) tells the user nothing about where they are → use the title to place them: the name of the page, or the period on screen.
- A change with no reference (`+12%`, `3 a menos!!`) → what it compares to: `+12% vs mês passado`.
- A final period on short interface strings (labels, buttons, headlines, captions) treats them as sentences → drop it; only full paragraphs end with a period.
- A field hint that chats with the user (`Type here to find whatever you need...`) instead of naming the field → state the purpose of the field in one or two words (`Buscar clientes`).
- Test the headline: does it state a capability that can be checked, for a defined audience? A headline that could fit any product fails → rewrite it with what this product does, for whom, in its own nouns.
- Placeholder people and companies (John Doe, Acme), or the same avatar for different people.

## Quick self-test

1. Remove the nav: would the first viewport still feel brand-specific?
2. Template test: swap the product name for another product's. If the screen still fits, push the direction harder in the copy, the visual and the signature detail ("Assinatura").
3. Is there more than one bold move? Cut until one remains.
4. Does every number, quote, and logo come from the brief or the user?
